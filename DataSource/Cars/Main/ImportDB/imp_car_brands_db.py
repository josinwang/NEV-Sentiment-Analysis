from pathlib import Path
import pandas as pd
import CarComments.DataBase.Python.imp_db_def as dbd

# Key parameters for file
file_dir = r'..\..\Data\CarBrands'
file_name = r'CarBrands_20260517220115_CL.csv'

# SQL Definition for import
sql_import_brands = '''
    INSERT INTO car_brands (
        source, brand_id, brand_name, business_status, on_sale_series_ct, is_active, reason
    )
    SELECT 
        source, brand_id, brand_name, business_status, on_sale_series_ct, is_active, reason
    FROM df_brands_db;
'''

# Read brands to DF object
df_brands = pd.read_csv(Path(file_dir, file_name), encoding='utf-8-sig')

# Check DF list
if df_brands is not None:

    # Initial DF object
    df_brands_db = pd.DataFrame()
    # Fill necessary columns
    df_brands_db['brand_id'] = df_brands['brand_id']
    df_brands_db['source'] = 'DCD'
    df_brands_db['brand_name'] = df_brands['brand_name']
    df_brands_db['business_status'] = df_brands['business_status']
    df_brands_db['on_sale_series_ct'] = df_brands['on_sale_series_count']
    df_brands_db['is_active'] = df_brands['is_active']
    df_brands_db['reason'] = df_brands['reason']

    # Connect to DuckDB
    db_connect = dbd.connect_db()
    # Check DB connect
    if db_connect:
        # Execute SQL for data importing
        dbd.execute_sql(db_connect, sql_import_brands, df_brands_db, 'df_brands_db')
        # Close connection
        db_connect.close()