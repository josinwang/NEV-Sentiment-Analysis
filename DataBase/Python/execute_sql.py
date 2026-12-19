import duckdb
from pathlib import Path
import imp_db_def as dbd

# Default parameters
db_name = 'car_comment.db'
db_folder = r'..\\'

sql = '''
    ALTER TABLE raw_videos_cl
        ALTER COLUMN is_noise SET DATA TYPE BOOLEAN;
'''

# Connect to DuckDB
db_path = Path(db_folder, db_name)

# Connect to DuckDB
db_connect = dbd.connect_db(db_path)

# Check connection
if db_connect:

    # Execute SQL for data import or update
    dbd.execute_sql(db_connect, sql)

    # close connection
    db_connect.close()