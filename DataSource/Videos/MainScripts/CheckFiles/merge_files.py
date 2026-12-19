import os
import pandas as pd

# Set parameters
folder = 'VideoFiles'
keyword = 'VideoList'
output_file = 'Merged.csv'

# Get whole path of folder
folder_path = os.getcwd() + f'\\{folder}'

# Create empty dataframe for merged CSV file
merged_df = pd.DataFrame()

# Loop files in folder
for filename in os.listdir(folder_path):
    # Check filename
    if filename.endswith('.csv') and keyword in filename:
        # Get complete file path
        file_path = os.path.join(folder_path, filename)
        # Print status
        print(f'Reading {file_path}')
        # Read CSV file
        df = pd.read_csv(file_path, encoding='utf-8-sig')
        # Merge CSV file
        merged_df = pd.concat([merged_df, df], ignore_index=True)

# Save merged CSV file to folder
merged_df.to_csv(os.path.join(folder_path, output_file), encoding='utf-8-sig', index=False)
# Print message
print(f'Merged to {output_file}')