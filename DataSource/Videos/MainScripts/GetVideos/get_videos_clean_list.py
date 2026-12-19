# Import package
import os, pandas as pd
from datetime import datetime

# Predefined folder and prefix
list_path = r'..\..\VideoFiles\VideoList_Merged'
clean_list_path = r'..\..\VideoFiles\VideoList_Clean'
list_prefix = 'VideoList_20260101-20260131'
list_format = '.csv'

# Filter rules for clean up
play_min = 10000
review_min = 100
tag_set = {'新能源', '电车', '电动车', '电动汽车'}      # Sets for keywords in tags

# Initial list for DF object
df_clean_list = []

# Loop files under original list folder
for file in os.listdir(list_path):

    # Check filename with prefix rule and format
    if file.startswith(list_prefix) and file.endswith(list_format):

        # Get full path for filename
        file_path = os.path.join(list_path, file)
        # Read CSV files to DF object
        df_list = pd.read_csv(file_path)
        # Add new column for review cl
        df_list.loc[:,'review_cl'] = ''

        # Filter rules for tag with keywords in set
        filter_tag = df_list['tag'].fillna('').str.split(',').apply(lambda tags: any(key in tag for tag in tags for key in tag_set))
        # Filter rules for title with keywords in set
        filter_title = df_list['title'].fillna('').apply(lambda title: any(key in title for key in tag_set))

        # Filter list based on rules
        df_filter = df_list.loc[
            # Filter rules for play and review counts
            (df_list['play'] >= play_min) & (df_list['review'] >= review_min) &
            # Filter rules for tag and title
            (filter_tag | filter_title)
        ]

        # Append filter DF object to clean list
        df_clean_list.append(df_filter)

# Check result clean DF
if df_clean_list:

    # Concatenate to the cleaned DF object
    df_clean = pd.concat(df_clean_list, ignore_index=True)

    # Remove duplicate video ID, keep last one
    df_clean.drop_duplicates(subset=['bvid'], keep='last', inplace=True)

    # Prepare filename and path for CSV saving
    filename = list_prefix + '_' + datetime.now().strftime('%Y%m%d%H%M%S') + '_CL' + list_format
    file_path = os.path.join(clean_list_path, filename)

    # Save to CSV file in target folder
    df_clean.to_csv(file_path, encoding = 'utf_8_sig', index=False)

    # Print message
    print(f'{filename} saved successfully!')