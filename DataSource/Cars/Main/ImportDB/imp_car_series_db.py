from pathlib import Path
import pandas as pd
import CarComments.DataBase.Python.imp_db_def as dbd

# Key parameters for file
file_dir = r'..\..\Data\CarSeries'
file_pattern = r'CarSeries_*[0-9]_CL.csv'

# SQL Definition for import
sql_import_series = '''
    INSERT INTO car_series (
        series_id, series_name, brand_id, sub_brand_id, sub_brand_name, 
        business_status, dcd_score, official_price
    )
    SELECT 
        series_id, series_name, brand_id, sub_brand_id, sub_brand_name, 
        business_status, dcd_score, official_price
    FROM df_series_db;
'''

# Initial value
df_series_list = []

# Loop all files based on prefix
for file in Path(file_dir).glob(f'{file_pattern}'):
    # Read CSV to dataframe
    df_series = pd.read_csv(file, encoding='utf_8_sig')
    # Append to DF list
    df_series_list.append(df_series)

# Check DF list
if df_series_list:

    # Merge DF list to one object
    df_merged = pd.concat(df_series_list, ignore_index=True)
    # Remove duplicate series ID (only keep last one)
    df_merged.drop_duplicates(subset='series_id', keep='last', inplace=True, ignore_index=True)

    # Initial DF object
    df_series_db = pd.DataFrame()
    # Fill columns from merged DF
    df_series_db['series_id'] = df_merged['series_id']
    df_series_db['series_name'] = df_merged['series_name']
    df_series_db['brand_id'] = df_merged['brand_id']
    df_series_db['sub_brand_id'] = df_merged['sub_brand_id']
    df_series_db['sub_brand_name'] = df_merged['sub_brand_name']
    df_series_db['business_status'] = df_merged['business_status']
    df_series_db['dcd_score'] = df_merged['dcd_score'].fillna(0).astype(int)
    df_series_db['official_price'] = df_merged['official_price']

    # Connect to DuckDB
    db_connect = dbd.connect_db()
    # Check DB connect
    if db_connect:
        # Execute SQL for data importing
        dbd.execute_sql(db_connect, sql_import_series, df_series_db, 'df_series_db')
        # Close connection
        db_connect.close()