# Import packages
from sklearn.model_selection import train_test_split
from pathlib import Path
# Import local packages
import CarComments.DataBase.Python.imp_db_def as dbd

# Default parameters
sql_path = r'SQL\select_train_data.sql'
data_folder = r'..\Data\Train'
data_version = 'v2'     # Seed 42
test_size = 0.2

# Connect to DuckDB
db_connect = dbd.connect_db()

# Get current path
cur_path = Path(__file__).resolve().parent
# Convert SQL path
sql_path = cur_path.parent / sql_path
# Get SQL content
sql = sql_path.read_text()

# Get selected datasets for validity
df_datasets_val = db_connect.execute(sql).df()
# Add and convert text column
df_datasets_val['text'] = (
    # Combine based no title, tags and comments
    '标题:' + df_datasets_val['title'].fillna('') + '\n' +
    '标签:' + df_datasets_val['tags'].fillna('') + '\n' 
    '评论:' + df_datasets_val['comment'].fillna('')
)
# Add and convert label validity column 0-1
df_datasets_val['label'] = df_datasets_val['validity'].apply(lambda x: 1 if x else 0).astype(int)
# Split train and evaluation data
df_train_val, df_eval_val = train_test_split(df_datasets_val, test_size=test_size, random_state=42)

# Prepare file path for train and evaluation
train_file_path = cur_path.parent / data_folder / f'train_data_{data_version}.csv'
eval_file_path = cur_path.parent / data_folder / f'eval_data_{data_version}.csv'

# Save train and evaluation file to data folder
df_train_val.to_csv(train_file_path, encoding='utf-8-sig', index=False)
df_eval_val.to_csv(eval_file_path, encoding='utf-8-sig', index=False)

# Print message
print(f'Train file saved successfully: {train_file_path}')
print(f'Evaluation file saved successfully: {eval_file_path}')

# Print len of dataset
print(len(df_train_val), len(df_eval_val))