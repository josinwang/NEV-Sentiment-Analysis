from pathlib import Path
import pandas as pd
from datetime import datetime

# Key parameters
file_dir = r'..\..\Data\CarSeries'
file_prefix = r'CarSeries'

# Initial value
df_series_list = []

# Loop all files based on prefix
for file in Path(file_dir).glob(f'{file_prefix}_*[0-9]_*.csv'):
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
    # Set file name
    file_name = f'{file_prefix}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv'
    # Set file path
    file_path = Path(file_dir, file_name)
    # Save to CSV file
    df_merged.to_csv(file_path, encoding='utf_8_sig', index=False)
    # Print message
    print(f'Merged file saved at {file_name}')