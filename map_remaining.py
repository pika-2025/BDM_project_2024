import pandas as pd

# Load sales and purchase
sales_df = pd.read_csv('data/sales_clean.csv')
purchase_df = pd.read_csv('data/purchase_clean.csv')

int_mapping = {
    '2" palangar police': 'Miscellaneous Tools', # Plunger Polish? Or plunger? leaving as Misc
    '2.5" bucket (888)': 'Plumbing Fixtures and Accessories',
    'ari bled hexa': 'Miscellaneous Tools', # Hacksaw blade
    'cement white 1kg': 'Lubricants and Adhesives',
    'chilim union cupi': 'Pipe Fittings',
    'compound tape (roll)': 'Lubricants and Adhesives',
    'dhaga': 'Lubricants and Adhesives', # Plumber thread
    'ezy drain clenar': 'Drainage and Waste Management',
    'goods': 'Miscellaneous Tools',
    'graval': 'Miscellaneous Tools',
    'greval tina tuf': 'Miscellaneous Tools',
    'guna cuting': 'Miscellaneous Tools',
    'mohri': 'Drainage and Waste Management', # Mohri/Drain
    'polambar paint 25gm': 'Lubricants and Adhesives', # Plumber paint
    'tep 9mtr': 'Lubricants and Adhesives',
    'teplon - l': 'Lubricants and Adhesives',
    'teplon tep 9mtr': 'Lubricants and Adhesives',
    'teplon tep v k d': 'Lubricants and Adhesives'
}

def re_map(row_cat, row_item):
    if row_cat == 'Miscellaneous Tools':
        item_l = str(row_item).lower()
        if item_l in int_mapping:
            return int_mapping[item_l]
    return row_cat

sales_df['Category'] = sales_df.apply(lambda row: re_map(row['Category'], row['Item']), axis=1)
purchase_df['Category'] = purchase_df.apply(lambda row: re_map(row['Category'], row['Item']), axis=1)

sales_df.to_csv('data/sales_clean.csv', index=False)
purchase_df.to_csv('data/purchase_clean.csv', index=False)

print(f"Mapped remaining stray items. Sales category counts:")
print(sales_df['Category'].value_counts())
