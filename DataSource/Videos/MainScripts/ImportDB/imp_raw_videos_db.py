# Import packages
import pandas as pd
import os
from CarComments.DataBase.Python import imp_db_def as dbd

# Default parameters
db_name = 'car_comment.db'
db_folder = r'..\..\..\..\DataBase'

file_prefix = 'VideoList_'
video_folder = r'..\..\..\Comments\VideoFiles'

# SQL Definition for import
sql_import_videos = '''
    INSERT INTO raw_videos (
        video_id, title, description, author, tags, platform, post_ts, 
        play_ct, review_ct, danmu_ct, favor_ct, duration, review_cl
    )
    SELECT 
        video_id, title, description, author, tags, platform, post_ts, 
        play_ct, review_ct, danmu_ct, favor_ct, duration, review_cl
    FROM df_videos_db
'''

# SQL Definition for update
sql_update_videos = '''
    UPDATE raw_videos AS raw
    SET like_ct = df.like_ct,
        update_ts = CURRENT_TIMESTAMP
    FROM df_videos_db AS df
    WHERE raw.video_id = df.video_id 
      AND raw.post_ts >= '2025-01-01'
      AND raw.post_ts < '2026-02-01'    
'''

# Initial list to collect DF object
df_videos_list = []

# Loop files under video folder
for file in os.listdir(video_folder):

    # Check file name and format
    if file.startswith(file_prefix) and file.endswith('CL.csv'):

        # Get full path for video file
        file_path = os.path.join(video_folder, file)
        # Read local CSV to pandas object
        df_videos = pd.read_csv(file_path)
        # Initial DF object
        df_videos_it = pd.DataFrame()

        # Convert raw DF columns and fill to DF database
        df_videos_it['video_id'] = df_videos['bvid']
        df_videos_it['title'] = df_videos['title']
        df_videos_it['description'] = df_videos['description']
        df_videos_it['author'] = df_videos['authoer']
        df_videos_it['tags'] = df_videos['tag']
        df_videos_it['platform'] = 'BILIBILI'
        df_videos_it['post_ts'] = pd.to_datetime(df_videos['pubdate'], format='%Y-%m-%d %H:%M:%S', errors='coerce')
        df_videos_it['play_ct'] = df_videos['play'].fillna(0).astype(int)
        df_videos_it['like_ct'] = df_videos['like'].fillna(0).astype(int)
        df_videos_it['review_ct'] = df_videos['review'].fillna(0).astype(int)
        df_videos_it['danmu_ct'] = df_videos['danmaku'].fillna(0).astype(int)
        df_videos_it['favor_ct'] = df_videos['favorites'].fillna(0).astype(int)
        df_videos_it['duration'] = df_videos['duration'].apply(dbd.convert_to_seconds)
        df_videos_it['top_review_ct'] = df_videos['review_cl'].fillna(0).astype(int)

        # Append DF object to the list
        df_videos_list.append(df_videos_it)

# Check collected DF list
if df_videos_list:

    # Concat to final DF object for DB update
    df_videos_db = pd.concat(df_videos_list, ignore_index=True)
    # Connect to DuckDB
    db_path = os.path.join(db_folder, db_name)
    # Connect to DuckDB
    db_connect = dbd.connect_db(db_path)
    # Check DB connect
    if db_connect:
        # Execute SQL for data importing
        dbd.execute_sql(db_connect, sql_import_videos, df_videos_db, 'df_videos_db')
        # Close connection
        db_connect.close()