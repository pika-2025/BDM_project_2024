import pandas as pd

def categorize_item(item_name):
    # Ensure item_name is a string before checking keywords
    item = str(item_name).lower()
    
    # 1. Motors and Pump System
    if any(k in item for k in ['motor', 'pump', 'submersible', 'monoblock', 'stator', 'rotor', 'impeller', 'statar', 'moter', 'pumr', 'painal board']):
        return 'Motors and Pump System'
        
    # 2. Storage and Water Supply
    if any(k in item for k in ['tank', 'storage', 'sintex', 'reservoir']):
        return 'Storage and Water Supply'
        
    # 3. Traps and Bends
    if any(k in item for k in ['trap', 'bend', 'nahani']):
        return 'Traps and Bends'
        
    # 4. Toilet and Sanitary Accessories
    if any(k in item for k in ['toilet', 'camod', 'commode', 'urinal', 'urin', 'cistern', 'flush', 'pan', 'seat', 'cover', 'jet', 'saifan']):
        return 'Toilet and Sanitary Accessories'
        
    # 5. Electrical Components and Wiring
    if any(k in item for k in ['wair', 'wire', 'cable', 'switch', 'mcb', 'electric', 'bulb', 'light', 'led', 'board', 'condesar', 'sefty ware']):
        return 'Electrical Components and Wiring'
        
    # 6. Lubricants and Adhesives
    if any(k in item for k in ['solvent', 'solvo', 'm-seal', 'teplon', 'teflon', 'tep', 'cement', 'adhesive', 'glue', 'tape', 'putty', 'lubricant', 'cpvc solvent', 'upvc solvent', 'grees']):
        return 'Lubricants and Adhesives'
        
    # 7. Valves and Taps
    if any(k in item for k in ['cock', 'tap', 'valve', 'fvc', 'mvc', 'fvt', 'mvt', 'f/w/v', 'spendal']):
        return 'Valves and Taps'
        
    # 8. Fasteners and Connectors
    if any(k in item for k in ['bolt', 'pin', 'screw', 'sckup', 'clamp', 'cilip', 'clip', 'fasnat', 'fasten', 'nail', 'kanti', 'nut', 'anchor', 'bracket', 'washer', 'basar', 'saddle', 'hook', 'huk', 'kalampu', 'kalmpu', 'tar g.i.']):
        return 'Fasteners and Connectors'
        
    # 9. Drainage and Waste Management
    if any(k in item for k in ['waste', 'wast', 'drain', 'gully', 'sewer', 'chamber', 'manhole']):
        return 'Drainage and Waste Management'
        
    # 10. Plumbing Fixtures and Accessories
    if any(k in item for k in ['shower', 'sink', 'besin', 'bassin', 'basin', 'baisin', 'faucet', 'spout', 'galli', 'jali', 'jaali', 'grating', 'rosette', 'swan neck', 'health faucet', 'cp', 'diverter', 'shop dish', 'self', 'closet', 'pedestal', 'wall hung', 'mixer', 'spendal dish', 'stend']):
        return 'Plumbing Fixtures and Accessories'
        
    # 11. Pipe Fittings (placed before Pipes to avoid trapping e.g. "pipe tee" in Pipes)
    if any(k in item for k in ['tee', 'elbow', 'socket', 'reducer', 'coupler', 'cuplor', 'union', 'cross', 'bush', 'plug', 'plag', 'cap', 'fitting', 'fiting', 'fta', 'mtp', 'mta', 'nipple', 'nepple', 'nepal', 'ferul', 'flange', 'conection', 'buss', 'mt', 'ft', 'adapter', 'adavter', 'adavtor', 'adptor', 'adap']):
        return 'Pipe Fittings'
        
    # 12. Pipes (broad catch-all for pipes and materials)
    if any(k in item for k in ['pipe', 'tube', 'pvc', 'swr', 'hdpe', 'cpvc', 'upvc']):
        return 'Pipes'
        
    # 13. Structural and Support Rods
    if any(k in item for k in ['rod', 'bar', 'channel', 'angle', 'beam', 'strut']):
        return 'Structural and Support Rods'
        
    # 14. Fallback bucket
    return 'Miscellaneous Tools'

def main():
    print("Loading data from 'data/sales_clean.csv' and 'data/purchase_clean.csv'...")
    sales_df = pd.read_csv('data/sales_clean.csv')
    purchase_df = pd.read_csv('data/purchase_clean.csv')
    
    unique_items_sales = sales_df['Item'].dropna().unique().tolist()
    unique_items_purchase = purchase_df['Item'].dropna().unique().tolist()
    all_unique = sorted(list(set(unique_items_sales + unique_items_purchase)))
    
    exact_mapping = {}
    try:
        cat_df = pd.read_csv('../og_data/Product_Category.csv')
        for col in cat_df.columns:
            category_name = col.strip()
            if 'Column1' in col or 'Unnamed' in col:
                category_name = 'Miscellaneous Tools'
            if category_name.lower() == 'drainage and waste management':
                category_name = 'Drainage and Waste Management'
            for item in cat_df[col].dropna():
                exact_mapping[str(item).strip().lower()] = category_name
        print(f"Loaded {len(exact_mapping)} exact item mappings from Product_Category.csv")
    except Exception as e:
        print(f"Could not load Product_Category.csv: {e}")

    def get_final_category(item):
        item_lower = str(item).strip().lower()
        if item_lower in exact_mapping:
            return exact_mapping[item_lower]
        return categorize_item(item)
        
    category_map = {item: get_final_category(item) for item in all_unique}
    
    sales_df['Category'] = sales_df['Item'].map(category_map)
    purchase_df['Category'] = purchase_df['Item'].map(category_map)
    
    print("\n--- Auto-Assigned Category Breakdown ---")
    category_counts = pd.Series(list(category_map.values())).value_counts()
    for cat, count in category_counts.items():
        print(f"{cat}: {count} items")
        
    sales_df.to_csv('data/sales_clean.csv', index=False)
    purchase_df.to_csv('data/purchase_clean.csv', index=False)
    print("\nSuccessfully updated 'Category' column and overwrote 'data/sales_clean.csv' & 'data/purchase_clean.csv'.")
    
    misc_items = [item for item, cat in category_map.items() if cat == 'Miscellaneous Tools']
    print(f"\n--- Miscellaneous Tools ({len(misc_items)} items requiring manual review) ---")
    for mi in misc_items:
        print(mi)

if __name__ == '__main__':
    main()
