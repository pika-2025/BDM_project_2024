import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Consistent color palette
COLORS = {
    'primary': '#3B82F6',    # Corporate Blue (Tailwind Blue 500)
    'success': '#10B981',    # Emerald 500
    'warning': '#F59E0B',    # Amber 500
    'danger': '#F43F5E',     # Rose 500
    'purple': '#8B5CF6',     # Violet 500
    'teal': '#14B8A6',       # Teal 500
    'abc': {'A': '#10B981', 'B': '#3B82F6', 'C': '#64748B'},  # Slate 500 for C
    'xyz': {'X': '#10B981', 'Y': '#3B82F6', 'Z': '#F43F5E'},
    'risk': {'Low': '#10B981', 'Medium': '#F59E0B', 'High': '#F97316', 'Critical': '#F43F5E'}
}

def monthly_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Monthly revenue as filled area, 3-month moving average as dashed line."""
    fig = go.Figure()
    if df.empty:
        return fig.update_layout(title="Monthly Revenue Trend (No Data)")

    # Area trace for Total Revenue
    fig.add_trace(go.Scatter(
        x=df['Year_Month'], y=df['Total_Revenue'],
        fill='tozeroy', mode='lines+markers',
        name='Monthly Revenue',
        line=dict(color=COLORS['primary']),
        fillcolor=f"rgba(37, 99, 235, 0.2)"
    ))

    # Dashed line for 3-month Moving Average
    if 'Moving_Avg_3M' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['Year_Month'], y=df['Moving_Avg_3M'],
            mode='lines', name='3-Month Moving Avg',
            line=dict(color=COLORS['warning'], dash='dash', width=3)
        ))

    # Peak and Trough annotations
    max_idx = df['Total_Revenue'].idxmax()
    min_idx = df['Total_Revenue'].idxmin()

    fig.add_annotation(
        x=df.loc[max_idx, 'Year_Month'], y=df.loc[max_idx, 'Total_Revenue'],
        text="Peak", showarrow=True, arrowhead=1, arrowcolor=COLORS['success'],
        bgcolor=COLORS['success'], font=dict(color="white")
    )
    fig.add_annotation(
        x=df.loc[min_idx, 'Year_Month'], y=df.loc[min_idx, 'Total_Revenue'],
        text="Trough", showarrow=True, arrowhead=1, arrowcolor=COLORS['danger'],
        bgcolor=COLORS['danger'], font=dict(color="white"), ay=40
    )

    fig.update_layout(
        title="Monthly Revenue Trend",
        xaxis_title="Month",
        yaxis_title="Revenue",
        hovermode="x unified",
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def category_bar_chart(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of categories by revenue colored by quartile."""
    if df.empty: return go.Figure()
    
    df = df.sort_values('Total_Revenue', ascending=True)
    # Determine quartiles
    df['Quartile'] = pd.qcut(df['Total_Revenue'], q=4, labels=['Q1', 'Q2', 'Q3', 'Q4'], duplicates='drop')
    
    # Colors: darkest for highest quartile
    q_colors = {'Q1': '#BFDBFE', 'Q2': '#60A5FA', 'Q3': '#2563EB', 'Q4': '#1E3A8A'}
    colors = df['Quartile'].map(q_colors).tolist()

    fig = go.Figure(go.Bar(
        x=df['Total_Revenue'],
        y=df['Category'],
        orientation='h',
        marker_color=colors,
        text=df['Total_Revenue'].apply(lambda x: f"₹{x:,.0f}"),
        textposition='outside'
    ))

    fig.update_layout(
        title="Revenue by Category",
        xaxis_title="Total Revenue",
        yaxis_title="Category",
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def abc_pareto_chart(df: pd.DataFrame) -> go.Figure:
    """Dual-axis chart — bars for item revenue, line for cumulative percentage."""
    if df.empty: return go.Figure()
    
    df = df.sort_values('Total_Revenue', ascending=False)
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Revenue Bars
    fig.add_trace(go.Bar(
        x=df['Item'], y=df['Total_Revenue'],
        name="Revenue", marker_color=COLORS['primary']
    ), secondary_y=False)

    # Cumulative % Line
    fig.add_trace(go.Scatter(
        x=df['Item'], y=df['Cumulative_Pct'],
        name="Cumulative %", mode="lines",
        line=dict(color=COLORS['danger'], width=2)
    ), secondary_y=True)

    # Ref lines
    fig.add_hline(y=80, line_dash="dash", line_color=COLORS['success'], 
                  annotation_text="80% (A Class)", secondary_y=True)
    fig.add_hline(y=95, line_dash="dash", line_color=COLORS['warning'], 
                  annotation_text="95% (B Class)", secondary_y=True)

    fig.update_layout(
        title="ABC Pareto Analysis",
        xaxis_title="Items (Sorted by Revenue)",
        
        showlegend=False,
        margin=dict(l=40, r=40, t=60, b=40)
    )
    fig.update_yaxes(title_text="Revenue", secondary_y=False)
    fig.update_yaxes(title_text="Cumulative %", range=[0, 105], secondary_y=True)
    
    # Hide x-axis labels if there are too many items
    if len(df) > 50:
        fig.update_xaxes(showticklabels=False)
        
    return fig

def abc_contribution_chart(df: pd.DataFrame) -> go.Figure:
    """Donut chart showing revenue share of A, B, C."""
    if df.empty: return go.Figure()
    
    total_rev = df['Total_Revenue'].sum()
    
    fig = px.pie(
        df, values='Total_Revenue', names='ABC_Class', hole=0.7,
        color='ABC_Class', color_discrete_map=COLORS['abc']
    )
    
    fig.update_layout(
        title="ABC Revenue Contribution",
        annotations=[dict(text=f"Total<br>₹{total_rev:,.0f}", x=0.5, y=0.5, font_size=16, showarrow=False)],
        
        margin=dict(l=20, r=20, t=60, b=20)
    )
    return fig

def xyz_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """Pie chart for X/Y/Z item count distribution."""
    if df.empty: return go.Figure()
    
    fig = px.pie(
        df, values='Item_Count', names='XYZ_Class',
        color='XYZ_Class', color_discrete_map=COLORS['xyz'],
        title="XYZ Volatility Distribution (Item Count)"
    )
    fig.update_layout( margin=dict(l=20, r=20, t=60, b=20))
    return fig

def cv_violin_chart(df: pd.DataFrame) -> go.Figure:
    """Violin plot of CV distribution per XYZ class."""
    if df.empty: return go.Figure()
    
    fig = px.violin(
        df, y="CV", x="XYZ_Class", color="XYZ_Class", box=True, points="all",
        color_discrete_map=COLORS['xyz'],
        hover_data=["Item"]
    )
    fig.update_layout(
        title="Demand Volatility (CV) Distribution by XYZ Class",
        xaxis_title="XYZ Class", yaxis_title="Coefficient of Variation (CV)",
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def matrix_heatmap(pivot_df: pd.DataFrame) -> go.Figure:
    """3x3 annotated heatmap of ABC-XYZ combined matrix."""
    if pivot_df.empty: return go.Figure()
    
    # Define labels mapped to intersections
    labels = {
        'AX': 'High Value\nStable', 'AY': 'High Value\nVariable', 'AZ': 'High Value\nVolatile',
        'BX': 'Med Value\nStable', 'BY': 'Med Value\nVariable', 'BZ': 'Med Value\nVolatile',
        'CX': 'Low Value\nStable', 'CY': 'Low Value\nVariable', 'CZ': 'Low Value\nVolatile'
    }

    z = pivot_df.values
    x = pivot_df.columns.tolist()
    y = pivot_df.index.tolist()
    
    # Create annotations string
    annotations = []
    for i, a_cls in enumerate(y):
        for j, x_cls in enumerate(x):
            count = z[i][j]
            label = labels.get(f"{a_cls}{x_cls}", "")
            annotations.append(f"<b>{count} items</b><br>{label}")
            
    # Reshape annotations to match z
    annotations = np.array(annotations).reshape(3, 3)
    
    fig = go.Figure(data=go.Heatmap(
        z=z, x=x, y=y,
        text=annotations,
        texttemplate="%{text}",
        colorscale="RdBu_r", # Diverging scale (blue to red reversed if desired, let's use standard)
        showscale=True
    ))

    fig.update_layout(
        title="ABC-XYZ Inventory Classification Matrix",
        xaxis_title="XYZ (Volatility)",
        yaxis_title="ABC (Value)",
        yaxis_autorange="reversed", # A at top
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def profit_margin_chart(df: pd.DataFrame) -> go.Figure:
    """Scatter plot: Revenue vs Margin, size=Profit, color=Category."""
    if df.empty: return go.Figure()
    
    fig = px.scatter(
        df, x="Total_Revenue", y="Avg_Margin_Pct", size="Total_Profit", color="Category",
        hover_name="Item",
        hover_data={"Total_Revenue": ":,.0f", "Avg_Margin_Pct": ":.1f", "Total_Profit": ":,.0f"}
    )
    
    med_rev = df['Total_Revenue'].median()
    med_mar = df['Avg_Margin_Pct'].median()
    
    fig.add_vline(x=med_rev, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_hline(y=med_mar, line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title="Profitability Matrix by Item",
        xaxis_title="Total Revenue (₹)",
        yaxis_title="Average Profit Margin (%)",
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    # Ensure size is reasonable
    fig.update_traces(marker=dict(sizemin=3))
    return fig

def customer_segment_chart(retail_data: dict, wholesale_data: dict) -> go.Figure:
    """Side-by-side bar chart comparing retail vs wholesale monthly revenue."""
    fig = go.Figure()
    
    r_months = list(retail_data.get('Monthly_Revenue', {}).keys())
    w_months = list(wholesale_data.get('Monthly_Revenue', {}).keys())
    all_months = sorted(list(set(r_months + w_months)))
    
    if not all_months:
        return fig.update_layout(title="Retail vs Wholesale Monthly Revenue (No Data)")
        
    r_vals = [retail_data.get('Monthly_Revenue', {}).get(m, 0) for m in all_months]
    w_vals = [wholesale_data.get('Monthly_Revenue', {}).get(m, 0) for m in all_months]

    fig.add_trace(go.Bar(x=all_months, y=r_vals, name='Retail', marker_color=COLORS['teal']))
    fig.add_trace(go.Bar(x=all_months, y=w_vals, name='Wholesale', marker_color=COLORS['purple']))

    fig.update_layout(
        title="Customer Segment Revenue Trend",
        xaxis_title="Month",
        yaxis_title="Revenue (₹)",
        barmode='group',
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def supplier_dependency_chart(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart. Red if Dependency > 30%."""
    if df.empty: return go.Figure()
    
    df = df.sort_values('Total_Spend', ascending=True)
    
    colors = [COLORS['danger'] if dep > 30 else COLORS['primary'] for dep in df['Supplier_Dependency_Pct']]
    
    fig = go.Figure(go.Bar(
        x=df['Total_Spend'], y=df['Supplier'],
        orientation='h', marker_color=colors,
        text=df['Supplier_Dependency_Pct'].apply(lambda x: f"{x:.1f}%"),
        textposition='auto'
    ))
    
    fig.update_layout(
        title="Supplier Spend & Dependency",
        xaxis_title="Total Spend (₹)",
        yaxis_title="Supplier",
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    # Add a visual threshold line for 30% if we mapped it along the X axis - but X is spend.
    return fig

def risk_score_chart(df: pd.DataFrame) -> go.Figure:
    """Scatter plot: x=ABC score, y=XYZ score, color=Risk_Tier, size=Risk_Score."""
    if df.empty: return go.Figure()
    
    # df needs Score_ABC, Score_XYZ
    if 'Score_ABC' not in df.columns or 'Score_XYZ' not in df.columns:
        return go.Figure()

    import numpy as np
    
    # Add jitter to prevent massive overlap since scores are clustered at 10, 25, 40
    plot_df = df.copy()
    plot_df['Jitt_ABC'] = plot_df['Score_ABC'] + np.random.uniform(-1.5, 1.5, size=len(plot_df))
    plot_df['Jitt_XYZ'] = plot_df['Score_XYZ'] + np.random.uniform(-1.5, 1.5, size=len(plot_df))

    fig = px.scatter(
        plot_df, x="Jitt_ABC", y="Jitt_XYZ", color="Risk_Tier", size="Risk_Score",
        hover_name="Item",
        color_discrete_map=COLORS['risk'],
        labels={"Jitt_ABC": "ABC Priority Score", "Jitt_XYZ": "XYZ Volatility Score"}
    )
    
    # Clean up axes
    fig.update_xaxes(tickvals=[10, 25, 40], ticktext=["C (10)", "B (25)", "A (40)"])
    fig.update_yaxes(tickvals=[10, 25, 40], ticktext=["X (10)", "Y (25)", "Z (40)"])
    
    # Label top 10 critical items
    top_10 = df.nlargest(10, 'Risk_Score')
    for i, row in top_10.iterrows():
        fig.add_annotation(
            x=row['Score_ABC'], y=row['Score_XYZ'],
            text=str(row['Item'])[:15], # Truncate long item names
            showarrow=True, arrowhead=0, ax=20, ay=-20,
            font=dict(size=10)
        )

    fig.update_layout(
        title="Stockout Risk Profile Matrix",
        xaxis_title="ABC Value Priority Score",
        yaxis_title="XYZ Volatility Priority Score",
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def basket_heatmap(df: pd.DataFrame) -> go.Figure:
    """Category co-occurrence matrix as heatmap."""
    if df.empty: return go.Figure()
    
    # df has ['Category_A', 'Category_B', 'Co_occurrence_Count', 'Support_Pct']
    # Need to pivot to matrix
    cats = list(set(df['Category_A'].unique().tolist() + df['Category_B'].unique().tolist()))
    matrix = pd.DataFrame(0, index=cats, columns=cats)
    
    for _, row in df.iterrows():
        ca, cb, count = row['Category_A'], row['Category_B'], row['Co_occurrence_Count']
        matrix.loc[ca, cb] = count
        matrix.loc[cb, ca] = count # Mirror

    # Create heatmap
    fig = px.imshow(
        matrix, 
        text_auto=True, 
        color_continuous_scale="Purples",
        aspect="auto"
    )
    
    fig.update_layout(
        title="Market Basket Co-occurrence Heatmap",
        xaxis_title="Category A",
        yaxis_title="Category B",
        
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig
