import re

with open('modules/charts.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the COLORS dictionary
colors_old = r"COLORS = \{.*?\}"
colors_new = """COLORS = {
    'primary': '#3B82F6',    # Corporate Blue (Tailwind Blue 500)
    'success': '#10B981',    # Emerald 500
    'warning': '#F59E0B',    # Amber 500
    'danger': '#F43F5E',     # Rose 500
    'purple': '#8B5CF6',     # Violet 500
    'teal': '#14B8A6',       # Teal 500
    'abc': {'A': '#10B981', 'B': '#3B82F6', 'C': '#64748B'},  # Slate 500 for C
    'xyz': {'X': '#10B981', 'Y': '#3B82F6', 'Z': '#F43F5E'},
    'risk': {'Low': '#10B981', 'Medium': '#F59E0B', 'High': '#F97316', 'Critical': '#F43F5E'}
}"""
content = re.sub(r'COLORS = \{.*?\n\}', colors_new, content, flags=re.DOTALL)

# Also update the q_colors in category_bar_chart
q_colors_old = r"q_colors = \{'Q1': '#BFDBFE', 'Q2': '#60A5FA', 'Q3': '#2563EB', 'Q4': '#1E3A8A'\}"
q_colors_new = "q_colors = {'Q1': '#1E293B', 'Q2': '#334155', 'Q3': '#2563EB', 'Q4': '#3B82F6'}"
content = content.replace(q_colors_old, q_colors_new)

# Remove `template="plotly_white",` from all update_layout calls so Streamlit's native dark theme takes over
content = content.replace('template="plotly_white",', '')
# Also handle cases where it isn't followed by a comma maybe
content = content.replace('template="plotly_white"', '')

with open('modules/charts.py', 'w', encoding='utf-8') as f:
    f.write(content)
