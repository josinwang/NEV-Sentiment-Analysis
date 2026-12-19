# Import packages
from pathlib import Path
from datetime import datetime
import logging
# Import local packages
import CarComments.DataBase.Python.imp_db_def as dbd


# ===========================================================
# Definition for Common functions
# ===========================================================

# Log control
log = False

# Definition for log file print
def start_log(folder):
    # Global parameter
    global log
    # Set default log path
    log_path = Path(__file__).resolve().parent / folder
    # Create folder if not exist
    log_path.mkdir(parents=True, exist_ok=True)
    # Get current timestamp
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    # Set full path of log file
    log_file_path = Path(log_path, f'log_{timestamp}.txt')
    # Configure logging parameters
    logging.basicConfig(
        # Parameters for logging
        filename=log_file_path,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filemode='a',  # Add new, not overwritten
        encoding='utf-8',
        force=True
    )
    # Change log
    log = True

# Definition for log file print
def print_message(message, console=True):
    # Check output
    if console:
        # Combine message
        full_message = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}: {message}"
        # Print message to console
        print(full_message)
    # Check log indicator
    if log:
        # Print to log file
        logging.info(message)

# Definition for generate batches
def iter_epochs(datasets, texts, size):
    # Loop ranges with batch size
    for i in range(0, len(datasets), size):
        # Calculate batch number
        epoch = i // size + 1
        # Return iter batch no and data
        yield epoch, datasets[i:i + size].copy(), texts[i:i + size]


# ===========================================================
# Definition for get source datas
# ===========================================================


# Definition for get train data
def load_datasets(sql_dir, db):
    # Print message
    print_message(f'Start loading datasets...')
    # Get current path
    cur_path = Path(__file__).resolve().parent
    # Get source file path based on prefix and version
    sql_path = (cur_path / sql_dir).resolve()
    # Read SQL content
    sql = sql_path.read_text()
    # Start execute DB SQL
    df_datasets = db.execute(sql).df()
    # Check DF object
    if df_datasets.empty:
        # Print message
        print_message('Datasets is empty.')
        # Raise error
        raise ValueError('Datasets is empty.')
    # Add and convert text column
    df_datasets['text'] = (
        # Combine based no title, tags and comments
            '标题:' + df_datasets['title'].fillna('') + '\n' +
            '标签:' + df_datasets['tags'].fillna('') + '\n'
            '评论:' + df_datasets['comment'].fillna('')
    )
    # Get texts and labels
    texts = df_datasets['text'].fillna('').tolist()
    # Return
    return df_datasets, texts


# ===========================================================
# Definition for save results
# ===========================================================


# Definition for save to DB
def save_to_db(df_datasets, sql_set, sql_val, db):
    # Check DB
    if not db:
        # Print message
        print_message(f'DB connection is None')
        # Raise error message
        raise RuntimeError('DB connection is None')
    # Print message
    print_message(f'Start saving data...')
    # Current directory
    cur_path = Path(__file__).resolve().parent
    # Get SQL path and SQL content
    sql_set = (cur_path / sql_set).resolve().read_text()
    sql_val = (cur_path / sql_val).resolve().read_text()
    # Prepare DF for validity table
    df_comments_val = df_datasets.copy()
    # Add common columns
    df_comments_val['llm_model'] = 'BERT'
    # Convert validity column
    df_comments_val['validity'] = df_comments_val['labels'].astype(int).astype(bool)
    df_comments_val['valid_prob'] = df_comments_val['probs_valid'].astype(float)
    # Try
    try:
        db.execute('BEGIN TRANSACTION')
        # Execute SQL to update datasets table
        dbd.execute_sql(db, sql_set, df_datasets, 'df_datasets', console=False)
        # Execute SQL to insert validity table
        dbd.execute_sql(db, sql_val, df_comments_val, 'df_comments_val', console=False)
        # Commit data
        db.execute('COMMIT')
        # Print message
        print_message(f'DB saved successfully')
    # Except handling
    except Exception as e:
        # Roll back
        db.execute('ROLLBACK')
        # Print message
        print_message(f'DB save failed {e}')
        # Raise error
        raise RuntimeError(f'DB save failed {e}') from e

# Definition for save to CSV
def save_to_csv(df_datasets, file_dir):
    # Print message
    print_message(f'Start saving data...')
    # Current directory
    cur_path = Path(__file__).resolve().parent
    # Get timestamp
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    # File path
    file_path = (cur_path / file_dir / f'Eval_{timestamp}.csv').resolve()
    # Check file path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    # Save to CSV file
    df_datasets.to_csv(file_path, encoding='utf-8-sig', index=False)
    # Print message
    print_message(f'File saved to {file_path}')