import re

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the entire style block using regex
style_pattern = re.compile(r'<style>.*?</style>', re.DOTALL)

css_new = """<style>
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
</style>"""

content = style_pattern.sub(css_new, content)

content = content.replace("border-top:4px solid #16A34A", "border-left:5px solid #10B981") 
content = content.replace("border-top:4px solid #2563EB", "border-left:5px solid #3B82F6") 
content = content.replace("border-top:4px solid #D97706", "border-left:5px solid #F59E0B") 
content = content.replace("border-top:4px solid #DC2626", "border-left:5px solid #F43F5E") 
content = content.replace("border-top:4px solid #0D9488", "border-left:5px solid #14B8A6") 
content = content.replace("border-top:4px solid #7C3AED", "border-left:5px solid #8B5CF6") 

content = content.replace("color:gray;", "color:#64748b;")

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)
