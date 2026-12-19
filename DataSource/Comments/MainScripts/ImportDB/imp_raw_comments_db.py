# Import packages
import pandas as pd
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as dbd

# Default parameters
db_name = 'car_comment.db'
db_folder = r'..\..\..\..\DataBase'

folder_prefix = 'Comments_20260101-20260131'
comments_folder = r'..\..\CommentsFiles'

# SQL Definition for import
sql_import_comments = '''
    INSERT INTO raw_comments (
        comment_id, video_id, post_ts, like_ct, username, comment, is_top
    )
    SELECT 
        comment_id, video_id, post_ts, like_ct, username, comment, is_top
    FROM df_comments_db;
'''

# Initial list to collect DF object
df_comments_list = []

# Loop files under comments folder
for folder in Path(comments_folder).iterdir():

    # Check whether folder existing and start with prefix
    if folder.is_dir() and folder.name.startswith(folder_prefix):

        # Global CSV files under the folder
        for file in folder.glob('*.csv'):

            # Get full path for comments file
            file_path = file.resolve()
            # Read local CSV to pandas object
            df_comments = pd.read_csv(file_path)
            # Initial DF object
            df_comments_it = pd.DataFrame()

            # Convert raw DF columns and fill to DF database
            df_comments_it['comment_id'] = df_comments['rpid']
            df_comments_it['video_id'] = file.stem
            df_comments_it['post_ts'] = pd.to_datetime(df_comments['time'], format='%Y-%m-%d %H:%M:%S', errors='coerce')
            df_comments_it['like_ct'] = df_comments['like'].fillna(0).astype(int)
            df_comments_it['username'] = df_comments['user_name']
            df_comments_it['comment'] = df_comments['message'].fillna('.')
            df_comments_it['is_top'] = True

            # Append DF object to the list
            df_comments_list.append(df_comments_it)

# Check collected DF list
if df_comments_list:

    # Concat to final DF object for DB update
    df_comments_db = pd.concat(df_comments_list, ignore_index=True)
    # Connect to DuckDB
    db_path = Path(db_folder, db_name)
    # Connect to DuckDB
    db_connect = dbd.connect_db(db_path)
    # Check DB connect
    if db_connect:
        # Execute SQL for data importing
        dbd.execute_sql(db_connect, sql_import_comments, df_comments_db, 'df_comments_db')
        # Close connection
        db_connect.close()