# Import packages
import pandas as pd
from tqdm import tqdm
import clean_videos_def as cvd
import CarComments.DataBase.Python.imp_db_def as dbd

# SQL Definition
sql_select_videos = '''
    SELECT vcl.*
        FROM main.raw_videos_cl AS vcl
        WHERE vcl.post_ts >= '2025-01-01' 
          AND vcl.post_ts < '2026-02-01'
'''

# SQL Definition
sql_select_comments = '''
    SELECT ccl.*
        FROM main.raw_comments_cl AS ccl
            INNER JOIN main.raw_videos_cl AS vcl
                    ON ccl.video_id = vcl.video_id
        WHERE vcl.post_ts >= '2025-01-01'
          AND vcl.post_ts < '2026-02-01'
'''

# SQL Definition for update
sql_update_videos = '''
    UPDATE raw_videos_cl AS vcl
        SET update_ts = CURRENT_TIMESTAMP,
            title = df_cl.title,
            description = df_cl.description,
            cl_review_ct = df_cl.cl_review_ct,
            is_noise = df_cl.is_noise,
            rules_hit = df_cl.rules_hit,
            reason = df_cl.reason,
            brands = df_cl.brands,
            series = df_cl.series
        FROM df_videos_cl AS df_cl
        WHERE vcl.VID = df_cl.VID;
'''

# Connect to DuckDB
db_connect = dbd.connect_db()

# Check DB connect
if db_connect:

    # Convert SQL result to DF
    df_videos_cl = db_connect.execute(sql_select_videos).df()
    # Convert SQL result to DF
    df_comments_cl = db_connect.execute(sql_select_comments).df()

    # Filter DF comments with noise as False
    df_comments_ft = df_comments_cl[df_comments_cl['is_noise'] == False]
    # Get count series per video id level
    cl_review_ct = df_comments_ft['video_id'].value_counts()
    # Map counts value to cl_review_ct based on video id
    df_videos_cl['cl_review_ct'] = df_videos_cl['video_id'].map(cl_review_ct).fillna(0).astype(int)

    # Setup tqdm progress bar
    tqdm.pandas(desc="Normalize video title: ", total=len(df_videos_cl))
    # Normalize comment text
    df_videos_cl['title'] = df_videos_cl['title'].progress_apply(cvd.normalize_text)
    # Setup tqdm progress bar
    tqdm.pandas(desc="Normalize video description: ", total=len(df_videos_cl))
    # Normalize comment text
    df_videos_cl['description'] = df_videos_cl['description'].progress_apply(cvd.normalize_text)


    # Setup tqdm progress bar
    tqdm.pandas(desc="Fill car brands: ", total=len(df_videos_cl))
    # Normalize comment text
    df_videos_cl['brands'] = df_videos_cl.progress_apply(cvd.fill_brands, db_connect=db_connect, axis=1)
    # Setup tqdm progress bar
    tqdm.pandas(desc="Fill car series: ", total=len(df_videos_cl))
    # Normalize comment text
    df_videos_cl['series'] = df_videos_cl.progress_apply(cvd.fill_series, db_connect=db_connect, axis=1)

    # Setup tqdm progress bar
    tqdm.pandas(desc="Check videos: ", total=len(df_videos_cl))
    # Perform clean check rules and then convert to tuple list
    check_rel = df_videos_cl.progress_apply(cvd.check_videos, axis=1).tolist()
    # Add check result to additional columns for clean DF object
    df_videos_cl[['is_noise', 'rules_hit', 'reason']] = pd.DataFrame(
        # Convert list to DF object with specified column name
        check_rel, columns=['is_noise', 'rules_hit', 'reason'], index=df_videos_cl.index
    )

    # Execute SQL update
    dbd.execute_sql(db_connect, sql_update_videos, df_videos_cl, 'df_videos_cl')
    # Close connection
    db_connect.close()