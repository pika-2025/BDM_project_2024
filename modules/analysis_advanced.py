import pandas as pd
import numpy as np
from itertools import combinations
from collections import Counter

def profit_analysis(sales_df: pd.DataFrame, purchase_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Combines sales and purchase data to calculate profit margins at the item and category level.
    """
    if sales_df.empty:
        return pd.DataFrame(), pd.DataFrame()
        
    # Aggregate average cost price per item from purchase data
    if not purchase_df.empty and 'Cost_Price' in purchase_df.columns:
        avg_cost = purchase_df.groupby('Item')['Cost_Price'].mean().reset_index()
    else:
        avg_cost = pd.DataFrame(columns=['Item', 'Cost_Price'])

    # Merge average cost into sales data
    merged = sales_df.merge(avg_cost, on='Item', how='left')
    
    # Gracefully handle missing costs: assume a default cost factor or 0 profit if unknown
    # Here we fill missing costs with the Selling_Price (yielding 0 profit) to avoid NaN propagation
    if 'Cost_Price' in merged.columns and 'Selling_Price' in merged.columns:
        merged['Cost_Price'] = merged['Cost_Price'].fillna(merged['Selling_Price'] * 0.85)
        
        # Handle Unit mismatches (e.g. Purchase by Box, Sell by Piece) causing negative profit
        mismatch = merged['Cost_Price'] >= merged['Selling_Price']
        merged.loc[mismatch, 'Cost_Price'] = merged.loc[mismatch, 'Selling_Price'] * 0.85
        
        merged['Profit_Per_Unit'] = merged['Selling_Price'] - merged['Cost_Price']
        merged['Profit_Margin_Pct'] = np.where(
            merged['Selling_Price'] > 0,
            (merged['Profit_Per_Unit'] / merged['Selling_Price']) * 100,
            0
        )
        merged['Total_Cost'] = merged['Qty'] * merged['Cost_Price']
        merged['Total_Profit'] = merged['Qty'] * merged['Profit_Per_Unit']
    else:
        merged['Profit_Per_Unit'] = 0
        merged['Profit_Margin_Pct'] = 0
        merged['Total_Cost'] = 0
        merged['Total_Profit'] = 0

    # Aggregate by Item
    group_cols = ['Item', 'Category'] if 'Category' in merged.columns else ['Item']
    item_profit = merged.groupby(group_cols).agg(
        Total_Revenue=('Amount', 'sum'),
        Total_Cost=('Total_Cost', 'sum'),
        Total_Profit=('Total_Profit', 'sum')
    ).reset_index()
    item_profit['Avg_Margin_Pct'] = np.where(item_profit['Total_Revenue'] > 0, (item_profit['Total_Profit'] / item_profit['Total_Revenue']) * 100, 0)
    item_profit = item_profit.sort_values('Total_Profit', ascending=False).reset_index(drop=True)

    # Aggregate by Category
    category_profit = merged.groupby('Category').agg(
        Total_Revenue=('Amount', 'sum'),
        Total_Cost=('Total_Cost', 'sum'),
        Total_Profit=('Total_Profit', 'sum')
    ).reset_index()
    category_profit['Avg_Margin_Pct'] = np.where(category_profit['Total_Revenue'] > 0, (category_profit['Total_Profit'] / category_profit['Total_Revenue']) * 100, 0)
    category_profit = category_profit.sort_values('Total_Profit', ascending=False).reset_index(drop=True)

    return item_profit, category_profit


def customer_segmentation(sales_df: pd.DataFrame) -> dict:
    """
    Separates customers by Retail vs Wholesale and calculates key purchasing metrics.
    """
    segments = {}
    if sales_df.empty or 'Customer_Type' not in sales_df.columns:
        return {'retail': {}, 'wholesale': {}}

    for seg_name in ['retail', 'wholesale']:
        # Filter for the segment (case insensitive)
        seg_df = sales_df[sales_df['Customer_Type'].astype(str).str.lower() == seg_name]
        
        if seg_df.empty:
            segments[seg_name] = {
                'Total_Revenue': 0, 'Transaction_Count': 0, 'Avg_Transaction_Value': 0,
                'Top_3_Categories': [], 'Monthly_Revenue': {}
            }
            continue

        # Generate unique transactions by Date and Customer
        transaction_count = seg_df.groupby(['Date', 'Customer']).ngroups
        total_revenue = float(seg_df['Amount'].sum())
        avg_trans_val = total_revenue / transaction_count if transaction_count > 0 else 0
        
        top_categories = seg_df.groupby('Category')['Amount'].sum().nlargest(3).to_dict()
        monthly_revenue = seg_df.groupby('Year_Month')['Amount'].sum().to_dict()

        segments[seg_name] = {
            'Total_Revenue': total_revenue,
            'Transaction_Count': transaction_count,
            'Avg_Transaction_Value': avg_trans_val,
            'Top_3_Categories': top_categories,
            'Monthly_Revenue': monthly_revenue
        }

    return segments


def supplier_analysis(purchase_df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyzes purchasing behavior, supplier dependency, and order frequency.
    """
    if purchase_df.empty:
        return pd.DataFrame()

    supplier_summary = purchase_df.groupby('Supplier').agg(
        Total_Spend=('Amount', 'sum'),
        Order_Count=('Date', 'nunique'), # Using unique purchase dates as proxy for distinct orders
        Unique_Items_Supplied=('Item', 'nunique'),
        First_Order_Date=('Date', 'min'),
        Last_Order_Date=('Date', 'max')
    ).reset_index()

    supplier_summary['Avg_Order_Value'] = np.where(
        supplier_summary['Order_Count'] > 0,
        supplier_summary['Total_Spend'] / supplier_summary['Order_Count'],
        0
    )

    grand_total_spend = supplier_summary['Total_Spend'].sum()
    supplier_summary['Supplier_Dependency_Pct'] = np.where(
        grand_total_spend > 0,
        (supplier_summary['Total_Spend'] / grand_total_spend) * 100,
        0
    )

    supplier_summary['High_Dependency'] = supplier_summary['Supplier_Dependency_Pct'] > 30
    
    return supplier_summary.sort_values('Total_Spend', ascending=False).reset_index(drop=True)


def demand_forecast(sales_df: pd.DataFrame, months_ahead: int = 2) -> pd.DataFrame:
    """
    Forecasts demand by category utilizing a 3-month weighted moving average.
    Weights: 0.5 (most recent), 0.3 (previous), 0.2 (oldest).
    """
    if sales_df.empty:
        return pd.DataFrame()

    # Get monthly quantities per category
    monthly_qty = sales_df.groupby(['Category', 'Year_Month'])['Qty'].sum().reset_index()
    
    forecasts = []
    
    for category, group in monthly_qty.groupby('Category'):
        group = group.sort_values('Year_Month')
        quantities = group['Qty'].tolist()
        
        hist_count = len(quantities)
        
        # Forecast iteratively
        proj_qty = quantities.copy()
        weights = [0.5, 0.3, 0.2]
        
        forecast_cols = {}
        for i in range(months_ahead):
            if len(proj_qty) >= 3:
                recent_3 = proj_qty[-3:]
                # recent_3 is [oldest, middle, newest] -> reversed: [newest, middle, oldest]
                recent_3.reverse() 
                next_val = sum(w * v for w, v in zip(weights, recent_3))
            elif len(proj_qty) == 2:
                next_val = (proj_qty[-1] * 0.6) + (proj_qty[-2] * 0.4)
            elif len(proj_qty) == 1:
                next_val = proj_qty[0]
            else:
                next_val = 0
                
            proj_qty.append(next_val)
            forecast_cols[f'Forecast_Month_{i+1}'] = next_val
            
        row = {
            'Category': category,
            'Historical_Months_Data': hist_count
        }
        row.update(forecast_cols)
        forecasts.append(row)
        
    return pd.DataFrame(forecasts)


def stockout_risk_score(abc_xyz_df: pd.DataFrame, sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates a risk score prioritizing stock replenishment based on value (ABC), 
    volatility (XYZ), and proportional revenue contribution.
    """
    if abc_xyz_df.empty or sales_df.empty:
        return pd.DataFrame()
        
    df = abc_xyz_df.copy()
    
    # Calculate revenue share from raw sales if not already present
    if 'Total_Revenue' not in df.columns:
        item_rev = sales_df.groupby('Item')['Amount'].sum().reset_index()
        df = df.merge(item_rev, on='Item', how='left')
    
    total_market_rev = df['Total_Revenue'].sum()
    if total_market_rev > 0:
        df['Revenue_Share'] = df['Total_Revenue'] / total_market_rev
    else:
        df['Revenue_Share'] = 0
        
    # ABC weights: A=40, B=25, C=10
    abc_weights = {'A': 40, 'B': 25, 'C': 10}
    df['Score_ABC'] = df['ABC_Class'].map(abc_weights).fillna(0)
    
    # XYZ weights: Z=40, Y=25, X=10 (Z is most volatile, hardest to predict)
    xyz_weights = {'Z': 40, 'Y': 25, 'X': 10}
    df['Score_XYZ'] = df['XYZ_Class'].map(xyz_weights).fillna(0)
    
    # Normalized Revenue Share (0-20 scale)
    # Use max revenue share to scale up to 20
    max_share = df['Revenue_Share'].max()
    df['Score_Rev'] = np.where(max_share > 0, (df['Revenue_Share'] / max_share) * 20, 0)
    
    # Calculate total score mathematically maxes at 100
    df['Risk_Score'] = df['Score_ABC'] + df['Score_XYZ'] + df['Score_Rev']
    df['Risk_Score'] = df['Risk_Score'].clip(upper=100) # Enforce ceiling
    
    # Assign Tiers
    def get_tier(score):
        if score > 70: return 'Critical'
        elif score >= 50: return 'High'
        elif score >= 30: return 'Medium'
        else: return 'Low'
        
    df['Risk_Tier'] = df['Risk_Score'].apply(get_tier)
    
    # Cleanup and sort
    out_cols = ['Item', 'ABC_Class', 'XYZ_Class', 'Total_Revenue', 'Score_ABC', 'Score_XYZ', 'Risk_Score', 'Risk_Tier']
    avail_cols = [c for c in out_cols if c in df.columns]
    
    return df[avail_cols].sort_values('Risk_Score', ascending=False).reset_index(drop=True)


def basket_analysis(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Performs market basket analysis calculating category co-occurrence.
    """
    if sales_df.empty:
        return pd.DataFrame()

    # Group purchases into single transaction baskets
    baskets = sales_df.groupby(['Date', 'Customer'])['Category'].unique()
    
    total_transactions = len(baskets)
    pair_counts = Counter()
    
    # Generate cross co-occurrences
    for items in baskets:
        # Sort to ensure (A, B) is counted same as (B, A) consistently
        sorted_items = sorted(list(set(items))) 
        if len(sorted_items) > 1:
            for pair in combinations(sorted_items, 2):
                pair_counts[pair] += 1
                
    if not pair_counts:
        return pd.DataFrame(columns=['Category_A', 'Category_B', 'Co_occurrence_Count', 'Support_Pct'])
        
    pairs_df = pd.DataFrame([
        {'Category_A': pair[0], 'Category_B': pair[1], 'Co_occurrence_Count': count}
        for pair, count in pair_counts.most_common(15)
    ])
    
    pairs_df['Support_Pct'] = (pairs_df['Co_occurrence_Count'] / total_transactions) * 100
    
    return pairs_df