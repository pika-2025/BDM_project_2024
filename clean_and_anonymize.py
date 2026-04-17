import pandas as pd
import numpy as np
import os

def clean_and_anonymize(sales_file, purchase_file):
    print("Starting data cleaning and anonymization process...")
    
    # --- 1. Read files ---
    def read_with_dynamic_header(filepath):
        try:
            if str(filepath).endswith('.csv'):
                try:
                    df = pd.read_csv(filepath, encoding='utf-8')
                except UnicodeDecodeError:
                    df = pd.read_csv(filepath, encoding='latin1')
            else:
                df = pd.read_excel(filepath)
                
            header_idx = None
            for i in range(min(10, len(df))):
                row = df.iloc[i].astype(str).str.lower()
                if any('date' in str(val) for val in row.values):
                    header_idx = i
                    break
                    
            if header_idx is not None:
                if str(filepath).endswith('.csv'):
                    try:
                        return pd.read_csv(filepath, skiprows=header_idx+1, encoding='utf-8')
                    except:
                        return pd.read_csv(filepath, skiprows=header_idx+1, encoding='latin1')
                else:
                    return pd.read_excel(filepath, skiprows=header_idx+1)
            return df
        except Exception as e:
            print(f"Error loading {filepath}: {e}")
            return None

    sales_df = read_with_dynamic_header(sales_file)
    if sales_df is None: return
    print(f"Successfully loaded {sales_file}")

    purchase_df = read_with_dynamic_header(purchase_file)
    if purchase_df is None: return
    print(f"Successfully loaded {purchase_file}")

    # Clean whitespace from column names to avoid key errors later
    sales_df.columns = sales_df.columns.astype(str).str.strip()
    purchase_df.columns = purchase_df.columns.astype(str).str.strip()

    # --- 2. Remove last row (column totals) ---
    sales_df = sales_df.iloc[:-1].copy()
    purchase_df = purchase_df.iloc[:-1].copy()

    # --- 3. Forward fill null values ---
    # Ensure columns exist before ffill (handling slight variations in naming)
    sales_date_col = next((c for c in sales_df.columns if 'date' in str(c).lower()), 'Date')
    sales_part_col = next((c for c in sales_df.columns if 'particular' in str(c).lower() or 'customer name' in str(c).lower()), 'Customer Name')
    sales_df[[sales_date_col, sales_part_col]] = sales_df[[sales_date_col, sales_part_col]].ffill()

    pur_date_col = next((c for c in purchase_df.columns if 'date' in str(c).lower()), 'Date')
    pur_name_col = next((c for c in purchase_df.columns if 'name' in str(c).lower() or 'particular' in str(c).lower()), 'Name')
    purchase_df[[pur_date_col, pur_name_col]] = purchase_df[[pur_date_col, pur_name_col]].ffill()

    # --- 4. Drop columns ---
    cols_to_drop_sales = ['Vch/Bill No', 'Vch/Bill No.', 'TIN/GSTIN No.', 'TIN/GSTIN No', 'Material Centre']
    cols_to_drop_sales = [c for c in cols_to_drop_sales if c in sales_df.columns]
    sales_df.drop(columns=cols_to_drop_sales, inplace=True, errors='ignore')

    if 'Material Centre' in purchase_df.columns:
        purchase_df.drop(columns=['Material Centre'], inplace=True)

    # --- 5. Convert Date to datetime ---
    sales_df['Date'] = pd.to_datetime(sales_df[sales_date_col], format='%d/%m/%Y', dayfirst=True, errors='coerce')
    purchase_df['Date'] = pd.to_datetime(purchase_df[pur_date_col], format='%d/%m/%Y', dayfirst=True, errors='coerce')

    # Remove rows where Date is still null following conversion
    sales_df.dropna(subset=['Date'], inplace=True)
    purchase_df.dropna(subset=['Date'], inplace=True)

    # --- 6. Anonymize Sales Customers & Add Customer_Type ---
    # Strip whitespace to ensure clean checking
    sales_df[sales_part_col] = sales_df[sales_part_col].astype(str).str.strip()
    
    # Identify wholesale vs retail
    is_wholesale = sales_df[sales_part_col].str.upper().str.startswith('M/S')
    sales_df['Customer_Type'] = np.where(is_wholesale, 'Wholesale', 'Retail')

    # Create mapping for anonymization
    unique_wholesale = sales_df.loc[is_wholesale, sales_part_col].unique()
    unique_retail = sales_df.loc[~is_wholesale, sales_part_col].unique()

    wholesale_mapping = {name: f"Wholesale_{i:03d}" for i, name in enumerate(unique_wholesale, 1)}
    retail_mapping = {name: f"Customer_{i:03d}" for i, name in enumerate(unique_retail, 1)}
    
    # Combine mappings and apply
    full_mapping = {**wholesale_mapping, **retail_mapping}
    sales_df['Customer'] = sales_df[sales_part_col].map(full_mapping)

    # Drop the original Particulars column since we have the anonymized 'Customer'
    if sales_part_col != 'Customer':
        sales_df.drop(columns=[sales_part_col], inplace=True)
    
    # Anonymize purchase suppliers
    purchase_df[pur_name_col] = purchase_df[pur_name_col].astype(str).str.strip()
    unique_suppliers = purchase_df[pur_name_col].unique()
    supplier_mapping = {name: f"Supplier_{i:03d}" for i, name in enumerate(unique_suppliers, 1)}
    purchase_df['Supplier'] = purchase_df[pur_name_col].map(supplier_mapping)
    
    if pur_name_col != 'Supplier':
        purchase_df.drop(columns=[pur_name_col], inplace=True)

    # --- 7. Rename columns for consistency ---
    # Assuming the remaining columns match the expected target metrics (Item, Qty, Unit, Price, Amount)
    # Target sales: [Date, Customer, Item, Qty, Unit, Selling_Price, Amount, Customer_Type]
    # Target purchase: [Date, Supplier, Item, Qty, Unit, Cost_Price, Amount]
    
    # Define a helper to rename remaining columns by matching substrings
    def rename_remaining(df, price_name):
        rename_dict = {}
        for col in df.columns:
            col_l = col.lower()
            if 'item' in col_l or 'product' in col_l: rename_dict[col] = 'Item'
            elif 'qty' in col_l or 'quantity' in col_l: rename_dict[col] = 'Qty'
            elif 'unit' in col_l: rename_dict[col] = 'Unit'
            elif 'price' in col_l or 'rate' in col_l: rename_dict[col] = price_name
            elif 'amount' in col_l or 'total' in col_l: rename_dict[col] = 'Amount'
        df.rename(columns=rename_dict, inplace=True)

    rename_remaining(sales_df, 'Selling_Price')
    rename_remaining(purchase_df, 'Cost_Price')
    
    # Enforce column ordering as much as possible, ignoring missing ones
    sales_order = ['Date', 'Customer', 'Item', 'Qty', 'Unit', 'Selling_Price', 'Amount', 'Customer_Type']
    sales_df = sales_df[[c for c in sales_order if c in sales_df.columns]]
    
    pur_order = ['Date', 'Supplier', 'Item', 'Qty', 'Unit', 'Cost_Price', 'Amount']
    purchase_df = purchase_df[[c for c in pur_order if c in purchase_df.columns]]

    # --- 8. Add time grouping columns ---
    for df in [sales_df, purchase_df]:
        df['Month'] = df['Date'].dt.month
        df['Month_Name'] = df['Date'].dt.strftime('%B')
        df['Year_Month'] = df['Date'].dt.strftime('%Y-%m')

    # --- 9. Save Files ---
    os.makedirs('data', exist_ok=True)
    sales_out = os.path.join('data', 'sales_clean.csv')
    purchase_out = os.path.join('data', 'purchase_clean.csv')
    
    sales_df.to_csv(sales_out, index=False)
    purchase_df.to_csv(purchase_out, index=False)

    # --- 10. Print Summary ---
    print("\n" + "="*40)
    print("CLEANING & ANONYMIZATION SUMMARY")
    print("="*40)
    
    print("\n--- SALES DATA ---")
    print(f"Total Rows: {len(sales_df)}")
    print(f"Date Range: {sales_df['Date'].min().strftime('%Y-%m-%d')} to {sales_df['Date'].max().strftime('%Y-%m-%d')}")
    print(f"Unique Items: {sales_df['Item'].nunique() if 'Item' in sales_df.columns else 'N/A'}")
    print(f"Unique Customers: {sales_df['Customer'].nunique() if 'Customer' in sales_df.columns else 'N/A'}")
    print(f"Null Values per Column:\n{sales_df.isnull().sum()}")

    print("\n--- PURCHASE DATA ---")
    print(f"Total Rows: {len(purchase_df)}")
    print(f"Date Range: {purchase_df['Date'].min().strftime('%Y-%m-%d')} to {purchase_df['Date'].max().strftime('%Y-%m-%d')}")
    print(f"Unique Items: {purchase_df['Item'].nunique() if 'Item' in purchase_df.columns else 'N/A'}")
    print(f"Unique Suppliers: {purchase_df['Supplier'].nunique() if 'Supplier' in purchase_df.columns else 'N/A'}")
    print(f"Null Values per Column:\n{purchase_df.isnull().sum()}")
    print("="*40)
    print(f"Files saved successfully to {sales_out} and {purchase_out}")

if __name__ == '__main__':
    # You can update the file paths here if they are located in a specific directory
    sales_path = '../og_data/Sales Data 2.xlsx'
    purchase_path = '../og_data/Purchase Data.xlsx'
    
    clean_and_anonymize(sales_path, purchase_path)
