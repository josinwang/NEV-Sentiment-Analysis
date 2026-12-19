from pathlib import Path
import pandas as pd
import CarComments.DataBase.Python.imp_db_def as dbd

# Key parameters for file
file_dir = r'..\..\Data\CarAlias'
file_name = r'CarAlias_20260617.csv'

# SQL Definition for import
sql_import_alias = r'''
    INSERT INTO car_alias (alias_type, source_id, alias_name)
        SELECT alias_type, source_id, alias_name
            FROM df_brands_db;
'''

# Read brands to DF object
df_alias = pd.read_csv(Path(file_dir, file_name), encoding='utf-8-sig')

# Check DF list
if df_alias is not None:

    # Initial DF object
    df_alias_db = pd.DataFrame()
    # Fill necessary columns
    df_alias_db['alias_type'] = df_alias['alias_type']
    df_alias_db['source_id'] = df_alias['source_id']
    df_alias_db['alias_name'] = df_alias['alias_name']

    # Connect to DuckDB
    db_connect = dbd.connect_db()

    # Check DB connect
    if db_connect:
        # Execute SQL for data importing
        dbd.execute_sql(db_connect, sql_import_alias, df_alias_db, 'df_brands_db')
        # Close connection
        db_connect.close()