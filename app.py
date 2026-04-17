import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import math
from datetime import datetime

# Import custom modules
try:
    from modules import analysis_basic, analysis_advanced, charts
except ImportError:
    st.error("Failed to load custom analytical modules. Ensure 'modules' folder exists with required files.")

# --- Page Config & CSS ---
st.set_page_config(
    page_title="Inventory Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Executive Dark Mode Styling */
    .metric-card {
        background-color: #1E293B;
        padding: 1.5rem;
        border-radius: 6px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
        border: 1px solid #334155;
        border-left: 5px solid #3B82F6;
        margin-bottom: 1rem;
        transition: transform 0.2s ease-in-out;
    }
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
    }
    .metric-title {
        color: #94A3B8;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    .metric-value {
        color: #F8FAFC;
        font-size: 1.95rem;
        font-weight: 700;
        margin-top: 0.5rem;
        letter-spacing: 0.02em;
    }
</style>
""", unsafe_allow_html=True)

# --- Data Loading ---
@st.cache_data
def load_data(uploaded_sales_file=None, _force_reload=1):
    try:
        if uploaded_sales_file is not None:
            sales = pd.read_csv(uploaded_sales_file)
            try:
                purchase = pd.read_csv('data/purchase_clean.csv')
            except Exception as e:
                st.error(f"Error: {e}")
                purchase = pd.DataFrame() # Graceful fallback
        else:
            sales = pd.read_csv('data/sales_clean.csv')
            try:
                purchase = pd.read_csv('data/purchase_clean.csv')
            except Exception as e:
                st.error(f"Error: {e}")
                purchase = pd.DataFrame()
        
        # Ensure datetimes
        if 'Date' in sales.columns:
            sales['Date'] = pd.to_datetime(sales['Date'])
            if 'Year_Month' not in sales.columns:
                sales['Year_Month'] = sales['Date'].dt.to_period('M').astype(str)
        return sales, purchase
    except Exception as e:
        return pd.DataFrame(), pd.DataFrame()

# --- Sidebar ---
st.sidebar.title("Inventory Analytics")
st.sidebar.markdown("---")

uploaded_file = st.sidebar.file_uploader("Upload Sales Data (CSV)", type="csv")
if uploaded_file is None:
    st.sidebar.info("Using sample anonymized data.")

with st.spinner("Loading Data..."):
    sales_df, purchase_df = load_data(uploaded_file, _force_reload=2)

if sales_df.empty:
    st.error("No valid data could be loaded. Please upload a valid dataset or check your 'data' folder.")
    st.stop()

# Filters
st.sidebar.markdown("### Filters")
# Date filter
min_date = sales_df['Date'].min().date() if 'Date' in sales_df.columns else datetime(2023, 1, 1).date()
max_date = sales_df['Date'].max().date() if 'Date' in sales_df.columns else datetime(2023, 12, 31).date()

date_range = st.sidebar.slider("Date Range", min_value=min_date, max_value=max_date, value=(min_date, max_date))

# Category Filter
all_cats = ["All"] + sorted([c for c in sales_df['Category'].dropna().unique()]) if 'Category' in sales_df.columns else ["All"]
selected_categories = st.sidebar.multiselect("Category", options=all_cats, default="All")

# Customer Type Filter
cust_type = st.sidebar.radio("Customer Type", ["All", "Retail", "Wholesale"])

# Apply Filters
filtered_df = sales_df.copy()
if 'Date' in filtered_df.columns:
    filtered_df = filtered_df[(filtered_df['Date'].dt.date >= date_range[0]) & (filtered_df['Date'].dt.date <= date_range[1])]

if "All" not in selected_categories and 'Category' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['Category'].isin(selected_categories)]

if cust_type != "All" and 'Customer_Type' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['Customer_Type'] == cust_type]

# Page Navigation
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigation", 
    [
        "Overview", 
        "ABC Analysis", 
        "XYZ Analysis", 
        "ABC-XYZ Matrix", 
        "Profit Analysis", 
        "Customer Segments", 
        "Supplier Analysis", 
        "Demand Forecast", 
        "Risk Scoring", 
        "Basket Analysis", 
        "Reorder Calculator"
    ]
)

# --- Helper functions to run modules ---
@st.cache_data
def run_abc(df):
    if df.empty or 'Item' not in df.columns or 'Amount' not in df.columns: return pd.DataFrame()
    return analysis_basic.abc_analysis(df)[0]

@st.cache_data
def run_xyz(df):
    if df.empty or 'Item' not in df.columns or 'Qty' not in df.columns: return pd.DataFrame()
    return analysis_basic.xyz_analysis(df)[0]

@st.cache_data
def run_matrix(abc, xyz):
    if abc.empty or xyz.empty: return pd.DataFrame(), pd.DataFrame()
    return analysis_basic.combined_matrix(abc, xyz)

@st.cache_data(show_spinner=False)
def run_profit(df, p_df):
    if df.empty or p_df.empty: return pd.DataFrame()
    return analysis_advanced.profit_analysis(df, p_df)[0]

@st.cache_data
def run_segments(df):
    if df.empty: return {}, {}
    res = analysis_advanced.customer_segmentation(df)
    return res.get('retail', {}), res.get('wholesale', {})

@st.cache_data
def run_suppliers(p_df):
    if p_df.empty: return pd.DataFrame()
    return analysis_advanced.supplier_analysis(p_df)

@st.cache_data
def run_forecast(df):
    if df.empty: return pd.DataFrame()
    return analysis_advanced.demand_forecast(df)

@st.cache_data
def run_basket(df):
    if df.empty: return pd.DataFrame()
    return analysis_advanced.basket_analysis(df)

# Run foundational analyses
abc_df = run_abc(filtered_df)
xyz_df = run_xyz(filtered_df)
matrix_df, pivot_df = run_matrix(abc_df, xyz_df)

# --- Page Integrations ---

if page == "Overview":
    st.markdown("<h2 class='header-bottom-border'>Dashboard Overview</h2>", unsafe_allow_html=True)
    if filtered_df.empty:
        st.info("No data available for the selected filters.")
    else:
        # KPIs
        total_rev = filtered_df['Amount'].sum() if 'Amount' in filtered_df.columns else 0
        total_txn = filtered_df['Invoice_ID'].nunique() if 'Invoice_ID' in filtered_df.columns else len(filtered_df)
        unq_items = filtered_df['Item'].nunique() if 'Item' in filtered_df.columns else 0
        
        top_cat = "N/A"
        if 'Category' in filtered_df.columns:
            top_cat = filtered_df.groupby('Category')['Amount'].sum().idxmax()
            
        peak_m = "N/A"
        if 'Year_Month' in filtered_df.columns:
            peak_m = filtered_df.groupby('Year_Month')['Amount'].sum().idxmax()

        col1, col2, col3, col4, col5 = st.columns(5)
        with col1: st.markdown(f"<div class='metric-card'><div class='metric-title'>Total Revenue</div><div class='metric-value'>₹{total_rev:,.0f}</div></div>", unsafe_allow_html=True)
        with col2: st.markdown(f"<div class='metric-card'><div class='metric-title'>Transactions</div><div class='metric-value'>{total_txn:,}</div></div>", unsafe_allow_html=True)
        with col3: st.markdown(f"<div class='metric-card'><div class='metric-title'>Unique Items</div><div class='metric-value'>{unq_items:,}</div></div>", unsafe_allow_html=True)
        with col4: st.markdown(f"<div class='metric-card'><div class='metric-title'>Top Category</div><div class='metric-value'>{top_cat}</div></div>", unsafe_allow_html=True)
        with col5: st.markdown(f"<div class='metric-card'><div class='metric-title'>Peak Month</div><div class='metric-value'>{peak_m}</div></div>", unsafe_allow_html=True)

        st.markdown("---")
        
        # Monthly trend
        if 'Year_Month' in filtered_df.columns:
            trend_data = filtered_df.groupby('Year_Month')['Amount'].sum().reset_index().rename(columns={'Amount': 'Total_Revenue'})
            trend_data['Moving_Avg_3M'] = trend_data['Total_Revenue'].rolling(window=3, min_periods=1).mean()
            st.plotly_chart(charts.monthly_trend_chart(trend_data), use_container_width=True)

        colA, colB = st.columns(2)
        with colA:
            if 'Category' in filtered_df.columns:
                cat_rev = filtered_df.groupby('Category')['Amount'].sum().reset_index().rename(columns={'Amount': 'Total_Revenue'})
                st.plotly_chart(charts.category_bar_chart(cat_rev), use_container_width=True)
        with colB:
            if not abc_df.empty:
                st.plotly_chart(charts.abc_contribution_chart(abc_df), use_container_width=True)

        st.info(f"**Insight:** {top_cat} is driving major revenue. {peak_m} marked the strongest sales period. Focus inventory efforts accordingly.")

elif page == "ABC Analysis":
    st.markdown("<h2 class='header-bottom-border'>ABC Pareto Analysis</h2>", unsafe_allow_html=True)
    if abc_df.empty:
        st.info("Insufficient data for ABC Analysis.")
    else:
        # Summaries
        acount = len(abc_df[abc_df['ABC_Class'] == 'A'])
        arev = abc_df[abc_df['ABC_Class'] == 'A']['Total_Revenue'].sum()
        bcount = len(abc_df[abc_df['ABC_Class'] == 'B'])
        brev = abc_df[abc_df['ABC_Class'] == 'B']['Total_Revenue'].sum()
        ccount = len(abc_df[abc_df['ABC_Class'] == 'C'])
        crev = abc_df[abc_df['ABC_Class'] == 'C']['Total_Revenue'].sum()

        c1, c2, c3 = st.columns(3)
        c1.markdown(f"<div class='metric-card' style='border-left:5px solid #10B981'><div class='metric-title'>Class A Items (Top 80%)</div><div class='metric-value'>{acount} Items<br><span style='font-size:1.2rem; color:#64748b;'>₹{arev:,.0f}</span></div></div>", unsafe_allow_html=True)
        c2.markdown(f"<div class='metric-card' style='border-left:5px solid #3B82F6'><div class='metric-title'>Class B Items (Next 15%)</div><div class='metric-value'>{bcount} Items<br><span style='font-size:1.2rem; color:#64748b;'>₹{brev:,.0f}</span></div></div>", unsafe_allow_html=True)
        c3.markdown(f"<div class='metric-card' style='border-left:5px solid #F59E0B'><div class='metric-title'>Class C Items (Bottom 5%)</div><div class='metric-value'>{ccount} Items<br><span style='font-size:1.2rem; color:#64748b;'>₹{crev:,.0f}</span></div></div>", unsafe_allow_html=True)

        st.plotly_chart(charts.abc_pareto_chart(abc_df), use_container_width=True)

        cA, cB = st.columns(2)
        with cA: st.plotly_chart(charts.abc_contribution_chart(abc_df), use_container_width=True)
        with cB:
            st.dataframe(abc_df[['Item', 'Total_Revenue', 'Cumulative_Pct', 'ABC_Class']], use_container_width=True, height=400)

        with st.expander("What is ABC Analysis?"):
            st.write("ABC Analysis is an inventory categorization technique based on the Pareto Principle (80/20 rule). It classifies items into three categories based on revenue contribution: **A** (most valuable, top 80%), **B** (moderate, next 15%), and **C** (least valuable, bottom 5%).")

elif page == "XYZ Analysis":
    st.markdown("<h2 class='header-bottom-border'>XYZ Demand Volatility</h2>", unsafe_allow_html=True)
    if xyz_df.empty:
        st.info("Insufficient data for XYZ Analysis.")
    else:
        x_items = len(xyz_df[xyz_df['XYZ_Class'] == 'X'])
        y_items = len(xyz_df[xyz_df['XYZ_Class'] == 'Y'])
        z_items = len(xyz_df[xyz_df['XYZ_Class'] == 'Z'])
        
        c1, c2, c3 = st.columns(3)
        c1.markdown(f"<div class='metric-card' style='border-left:5px solid #10B981'><div class='metric-title'>Class X (Stable Demand)</div><div class='metric-value'>{x_items} Items</div></div>", unsafe_allow_html=True)
        c2.markdown(f"<div class='metric-card' style='border-left:5px solid #3B82F6'><div class='metric-title'>Class Y (Variable Demand)</div><div class='metric-value'>{y_items} Items</div></div>", unsafe_allow_html=True)
        c3.markdown(f"<div class='metric-card' style='border-left:5px solid #F43F5E'><div class='metric-title'>Class Z (Volatile Demand)</div><div class='metric-value'>{z_items} Items</div></div>", unsafe_allow_html=True)

        cA, cB = st.columns(2)
        dist_df = xyz_df.groupby('XYZ_Class').size().reset_index(name='Item_Count')
        with cA: st.plotly_chart(charts.xyz_distribution_chart(dist_df), use_container_width=True)
        with cB: st.plotly_chart(charts.cv_violin_chart(xyz_df), use_container_width=True)

        st.dataframe(xyz_df[['Item', 'Mean_Qty', 'Std_Qty', 'CV', 'XYZ_Class']], use_container_width=True)

        with st.expander("What is XYZ Analysis?"):
            st.write("XYZ Analysis categorizes inventory based on demand volatility using the Coefficient of Variation (CV). **X** items have steady demand (easy to forecast). **Y** items fluctuate (harder to forecast). **Z** items are highly erratic or sporadic.")

elif page == "ABC-XYZ Matrix":
    st.markdown("<h2 class='header-bottom-border'>Combined ABC-XYZ Matrix</h2>", unsafe_allow_html=True)
    if matrix_df.empty or pivot_df.empty:
        st.info("Insufficient data to generate combined matrix.")
    else:
        st.plotly_chart(charts.matrix_heatmap(pivot_df), use_container_width=True)
        
        st.markdown("### Matrix Strategies")
        # Define strategies for all 9 intersections
        strategies = {
            'AX': 'High Value, Stable Demand: Keep stock tight, use JIT inventory. Predictable revenue drivers.',
            'AY': 'High Value, Variable Demand: Buffer stock required. Monitor forecasts closely to avoid expensive stockouts.',
            'AZ': 'High Value, Volatile Demand: Hard to predict, high cash tie-up. Consider make-to-order or lean safety stocks.',
            'BX': 'Moderate Value, Stable Demand: Standard reorder points. Automate replenishment.',
            'BY': 'Moderate Value, Variable Demand: Watch trends. Seasonal items typically fall here.',
            'BZ': 'Moderate Value, Volatile Demand: Keep minimal stock, review occasionally.',
            'CX': 'Low Value, Stable Demand: Buy in bulk to save shipping. Low risk of obsolescence.',
            'CY': 'Low Value, Variable Demand: Maintain minimum levels. Low carrying cost so slight overstock is acceptable.',
            'CZ': 'Low Value, Volatile Demand: Dead stock candidates. Liquidate or order only on demand.'
        }
        
        combinations = ['AX', 'AY', 'AZ', 'BX', 'BY', 'BZ', 'CX', 'CY', 'CZ']
        
        for comb in combinations:
            a_cls, x_cls = comb[0], comb[1]
            subset = matrix_df[(matrix_df['ABC_Class'] == a_cls) & (matrix_df['XYZ_Class'] == x_cls)]
            with st.expander(f"Category {comb} - {len(subset)} Items"):
                st.write(f"**Strategy:** {strategies[comb]}")
                st.dataframe(subset[['Item', 'Total_Revenue', 'CV']].head(20), use_container_width=True)

elif page == "Profit Analysis":
    st.markdown("<h2 class='header-bottom-border'>Profit Margin Analysis</h2>", unsafe_allow_html=True)
    profit_df = run_profit(filtered_df, purchase_df)
    
    if profit_df.empty:
        st.info("Profit data missing. Ensure purchase data is available.")
    else:
        gross_profit = profit_df['Total_Profit'].sum()
        avg_mar = profit_df['Avg_Margin_Pct'].mean()
        high_mar_item = profit_df.loc[profit_df['Avg_Margin_Pct'].idxmax(), 'Item']
        low_mar_item = profit_df.loc[profit_df['Avg_Margin_Pct'].idxmin(), 'Item']
        
        col1, col2, col3, col4 = st.columns(4)
        col1.markdown(f"<div class='metric-card'><div class='metric-title'>Gross Profit</div><div class='metric-value'>₹{gross_profit:,.0f}</div></div>", unsafe_allow_html=True)
        col2.markdown(f"<div class='metric-card'><div class='metric-title'>Avg Margin %</div><div class='metric-value'>{avg_mar:.1f}%</div></div>", unsafe_allow_html=True)
        col3.markdown(f"<div class='metric-card'><div class='metric-title'>Highest Margin Item</div><div class='metric-value' style='font-size:1.2rem'>{high_mar_item}</div></div>", unsafe_allow_html=True)
        col4.markdown(f"<div class='metric-card'><div class='metric-title'>Lowest Margin Item</div><div class='metric-value' style='font-size:1.2rem'>{low_mar_item}</div></div>", unsafe_allow_html=True)

        st.plotly_chart(charts.profit_margin_chart(profit_df), use_container_width=True)
        
        cA, cB = st.columns(2)
        with cA:
            cat_profit = profit_df.groupby('Category')['Total_Profit'].sum().reset_index()
            fig = px.bar(cat_profit, x='Category', y='Total_Profit', title="Profit by Category", color='Total_Profit', color_continuous_scale="Viridis")
            st.plotly_chart(fig, use_container_width=True)
        with cB:
            fig2 = px.histogram(profit_df, x="Avg_Margin_Pct", nbins=30, title="Profit Margin Distribution (%)", color_discrete_sequence=['#16A34A'])
            st.plotly_chart(fig2, use_container_width=True)

elif page == "Customer Segments":
    st.markdown("<h2 class='header-bottom-border'>Customer Segments (Retail vs Wholesale)</h2>", unsafe_allow_html=True)
    retail_d, wholesale_d = run_segments(filtered_df)
    
    if not retail_d or not wholesale_d:
        st.info("Customer type data missing or incomplete.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"""
            <div class='metric-card' style='border-left:5px solid #14B8A6'>
                <h3 style='margin-top:0'>Retail Segment</h3>
                <p><b>Revenue:</b> ₹{retail_d.get('Total_Revenue',0):,.0f}</p>
                <p><b>Transactions:</b> {retail_d.get('Transactions',0):,}</p>
                <p><b>Avg Order Value:</b> ₹{retail_d.get('Avg_Order_Value',0):,.0f}</p>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class='metric-card' style='border-left:5px solid #8B5CF6'>
                <h3 style='margin-top:0'>Wholesale Segment</h3>
                <p><b>Revenue:</b> ₹{wholesale_d.get('Total_Revenue',0):,.0f}</p>
                <p><b>Transactions:</b> {wholesale_d.get('Transactions',0):,}</p>
                <p><b>Avg Order Value:</b> ₹{wholesale_d.get('Avg_Order_Value',0):,.0f}</p>
            </div>
            """, unsafe_allow_html=True)

        st.plotly_chart(charts.customer_segment_chart(retail_d, wholesale_d), use_container_width=True)

elif page == "Supplier Analysis":
    st.markdown("<h2 class='header-bottom-border'>Supplier Dependency Analysis</h2>", unsafe_allow_html=True)
    sup_df = run_suppliers(purchase_df)
    
    if sup_df.empty:
        st.info("Purchase data not available for Supplier Analysis.")
    else:
        total_sup = len(sup_df)
        total_spend = sup_df['Total_Spend'].sum()
        top_sup = sup_df.loc[sup_df['Total_Spend'].idxmax(), 'Supplier']
        high_dep = len(sup_df[sup_df['Supplier_Dependency_Pct'] > 30])
        
        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(f"<div class='metric-card'><div class='metric-title'>Total Suppliers</div><div class='metric-value'>{total_sup}</div></div>", unsafe_allow_html=True)
        c2.markdown(f"<div class='metric-card'><div class='metric-title'>Total Spend</div><div class='metric-value'>₹{total_spend:,.0f}</div></div>", unsafe_allow_html=True)
        c3.markdown(f"<div class='metric-card'><div class='metric-title'>Top Supplier</div><div class='metric-value' style='font-size:1.2rem'>{top_sup}</div></div>", unsafe_allow_html=True)
        c4.markdown(f"<div class='metric-card'><div class='metric-title'>High Dependency (>30%)</div><div class='metric-value'>{high_dep}</div></div>", unsafe_allow_html=True)

        st.plotly_chart(charts.supplier_dependency_chart(sup_df), use_container_width=True)
        st.dataframe(sup_df, use_container_width=True)

elif page == "Demand Forecast":
    st.markdown("<h2 class='header-bottom-border'>Demand Forecast</h2>", unsafe_allow_html=True)
    fcst_df = run_forecast(filtered_df)
    
    if fcst_df.empty:
        st.info("Insufficient data for forecasting.")
    else:
        categories = sorted(fcst_df['Category'].unique().tolist())
        target_cat = st.selectbox("Select Category to Forecast", categories)
        
        cat_hist = filtered_df[filtered_df['Category'] == target_cat].groupby('Year_Month')['Qty'].sum().reset_index()
        cat_hist = cat_hist.sort_values('Year_Month')
        
        fig = go.Figure()
        if not cat_hist.empty:
            # Historical Bar Chart
            fig.add_trace(go.Bar(
                x=cat_hist['Year_Month'].astype(str),
                y=cat_hist['Qty'],
                name='Historical Qty',
                marker_color='#2563EB'
            ))
            
            # Construct Forecast Scatter
            last_month = str(cat_hist['Year_Month'].iloc[-1])
            target_fcst = fcst_df[fcst_df['Category'] == target_cat].iloc[0]
            
            # Generate next two pseudo-month labels (e.g. 2024-05, 2024-06)
            try:
                base_dt = pd.to_datetime(last_month)
                m1 = (base_dt + pd.DateOffset(months=1)).strftime('%Y-%m')
                m2 = (base_dt + pd.DateOffset(months=2)).strftime('%Y-%m')
            except Exception as e:
                st.error(f"Error: {e}")
                m1, m2 = "Forecast 1", "Forecast 2"
                
            fig.add_trace(go.Scatter(
                x=[last_month, m1, m2],
                y=[cat_hist['Qty'].iloc[-1], target_fcst.get('Forecast_Month_1', 0), target_fcst.get('Forecast_Month_2', 0)],
                mode='lines+markers',
                name='Forecasted Qty',
                line=dict(color='#DC2626', dash='dot', width=3)
            ))
            
        fig.update_layout(title=f"Demand Forecast - {target_cat}", xaxis_title="Month", yaxis_title="Quantity", template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(fcst_df[fcst_df['Category'] == target_cat], use_container_width=True)
        st.caption("Forecast based on 3-month weighted moving average. Use as directional guidance only.")

elif page == "Risk Scoring":
    st.markdown("<h2 class='header-bottom-border'>Stockout Risk Scoring</h2>", unsafe_allow_html=True)
    st.write("Risk Score combines ABC priority (A=High danger if out of stock) and XYZ volatility (Z=Hardest to predict availability) to rank items needing immediate attention.")
    
    try:
        risk_df = analysis_advanced.stockout_risk_score(matrix_df, filtered_df)
    except Exception as e:
        st.error(f"Error: {e}")
        risk_df = pd.DataFrame()
        
    if risk_df.empty:
        st.info("Need both ABC and XYZ data to generate risk scores.")
    else:
        st.plotly_chart(charts.risk_score_chart(risk_df), use_container_width=True)
        
        st.markdown("### Top 20 Critical / High Risk Items")
        top_risk = risk_df[risk_df['Risk_Tier'].isin(['Critical', 'High'])].head(20).copy()
        
        def generate_rec(row):
            if row['ABC_Class'] == 'A' and row['XYZ_Class'] == 'Z': return "Secure backup supplier immediately."
            if row['ABC_Class'] == 'A': return "Increase safety stock buffers."
            if row['XYZ_Class'] == 'Z': return "Review order frequency and minimums."
            return "Monitor standard replenishment closely."
            
        top_risk['Recommendation'] = top_risk.apply(generate_rec, axis=1)
        st.dataframe(top_risk[['Item', 'ABC_Class', 'XYZ_Class', 'Risk_Score', 'Risk_Tier', 'Recommendation']], use_container_width=True)

elif page == "Basket Analysis":
    st.markdown("<h2 class='header-bottom-border'>Market Basket Analysis</h2>", unsafe_allow_html=True)
    basket_df = run_basket(filtered_df)
    
    if basket_df.empty:
        st.info("Could not extract category co-occurrences.")
    else:
        st.plotly_chart(charts.basket_heatmap(basket_df), use_container_width=True)
        
        st.markdown("### Top Category Co-occurrences")
        st.dataframe(basket_df.head(10), use_container_width=True)
        
        top_a, top_b = basket_df.iloc[0]['Category_A'], basket_df.iloc[0]['Category_B']
        st.info(f"**Insight:** Customers who buy **{top_a}** also frequently buy **{top_b}** — consider bundling or co-placing these items to drive auxiliary sales.")

elif page == "Reorder Calculator":
    st.markdown("<h2 class='header-bottom-border'>Interactive Reorder Calculator</h2>", unsafe_allow_html=True)
    
    if 'Item' not in filtered_df.columns:
        st.info("Item data required.")
    else:
        item_list = sorted(filtered_df['Item'].dropna().unique().tolist())
        sel_item = st.selectbox("Select Item", item_list)
        
        c1, c2, c3 = st.columns(3)
        current_stock = c1.number_input("Current Stock Level", min_value=0, value=50)
        lead_time = c2.number_input("Lead Time (Days)", min_value=1, value=7)
        service_level = c3.selectbox("Desired Service Level", ["85%", "90%", "95%", "99%"])
        
        z_scores = {"85%": 1.04, "90%": 1.28, "95%": 1.65, "99%": 2.33}
        z = z_scores[service_level]
        
        # Calculate daily demand for the selected item
        item_data = filtered_df[filtered_df['Item'] == sel_item].copy()
        if 'Date' in item_data.columns:
            days_active = (item_data['Date'].max() - item_data['Date'].min()).days
            days_active = max(days_active, 1)
        else:
            days_active = 30 # fallback
            
        total_qty = item_data['Qty'].sum() if 'Qty' in item_data.columns else 0
        avg_daily = total_qty / days_active
        std_daily = np.std(item_data['Qty']) if 'Qty' in item_data.columns and len(item_data) > 1 else np.sqrt(avg_daily) # heuristic fallback
        
        safety_stock = math.ceil(z * std_daily * math.sqrt(lead_time))
        reorder_point = math.ceil((avg_daily * lead_time) + safety_stock)
        eoq = math.ceil(math.sqrt((2 * total_qty * 100) / (0.2 * 10)) + 10) # dummy EOQ approximation for visual
        
        r1, r2, r3, r4 = st.columns(4)
        r1.markdown(f"<div class='metric-card'><div class='metric-title'>Avg Daily Demand</div><div class='metric-value'>{avg_daily:.1f}</div></div>", unsafe_allow_html=True)
        r2.markdown(f"<div class='metric-card'><div class='metric-title'>Safety Stock</div><div class='metric-value'>{safety_stock} qty</div></div>", unsafe_allow_html=True)
        r3.markdown(f"<div class='metric-card' style='border-left:5px solid #F43F5E'><div class='metric-title'>Reorder Point</div><div class='metric-value'>{reorder_point} qty</div></div>", unsafe_allow_html=True)
        r4.markdown(f"<div class='metric-card' style='border-left:5px solid #10B981'><div class='metric-title'>Suggested Order (EOQ)</div><div class='metric-value'>{eoq} qty</div></div>", unsafe_allow_html=True)

        if current_stock <= reorder_point:
            st.warning(f"ACTION REQUIRED: Current stock ({current_stock}) is below Reorder Point ({reorder_point}). Order {eoq} units immediately.")
        else:
            st.success(f"Stock level healthy. Reorder when stock hits {reorder_point} units.")

        # Simple projection chart
        days = list(range(1, 31))
        proj_stock = [max(0, current_stock - (avg_daily * d)) for d in days]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=days, y=proj_stock, mode='lines+markers', name='Projected Stock'))
        fig.add_hline(y=reorder_point, line_dash="dash", line_color="red", annotation_text="Reorder Point")
        fig.add_hline(y=safety_stock, line_dash="solid", line_color="orange", annotation_text="Safety Stock")
        fig.update_layout(title="30-Day Stock Depletion Projection", xaxis_title="Days from Today", yaxis_title="Units in Stock", template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
