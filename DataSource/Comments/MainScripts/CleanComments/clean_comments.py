# Import packages
import pandas as pd
from tqdm import tqdm
import clean_comments_def as ccd
import CarComments.DataBase.Python.imp_db_def as dbd

# SQL Definition for import
sql_select_comments = '''
    SELECT c.CID, v.title, c.comment
    FROM main.raw_comments_cl AS c
    INNER JOIN main.raw_videos AS v
        ON c.video_id = v.video_id
    WHERE v.post_ts >= '2025-01-01'
      AND v.post_ts < '2026-02-01'
'''

# SQL Definition for update
sql_update_comments = '''
    UPDATE raw_comments_cl
    SET update_ts = CURRENT_TIMESTAMP,
        comment = df_cl.comment,
        is_noise = df_cl.is_noise,
        rules_hit = df_cl.rules_hit,
        reason = df_cl.reason
    FROM df_comments_cl AS df_cl
    WHERE raw_comments_cl.CID = df_cl.CID;
'''

# Connect to DuckDB
db_connect = dbd.connect_db()

# Check DB connect
if db_connect:

    # Execute SQL for data selection
    dbd.execute_sql(db_connect, sql_select_comments)
    # Convert selection result to DF
    df_comments_cl = db_connect.df()

    # Setup tqdm progress bar
    tqdm.pandas(desc="Normalize text: ", total=len(df_comments_cl))
    # Normalize comment text
    df_comments_cl['comment'] = df_comments_cl['comment'].progress_apply(ccd.normalize_text)

    # Setup tqdm progress bar
    tqdm.pandas(desc="Check comments: ", total=len(df_comments_cl))
    # Perform clean check rules and then convert to tuple list
    check_rel = df_comments_cl['comment'].progress_apply(ccd.check_comments).tolist()
    # Add check result to additional columns for clean DF object
    df_comments_cl[['is_noise', 'rules_hit', 'reason']] = pd.DataFrame(
        # Convert list to DF object with specified column name
        check_rel, columns=['is_noise', 'rules_hit', 'reason'], index=df_comments_cl.index
    )

    # Execute SQL update
    dbd.execute_sql(db_connect, sql_update_comments, df_comments_cl, 'df_comments_cl')

    # Close connection
    db_connect.close()