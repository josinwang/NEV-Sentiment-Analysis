# Import package and modules
from get_comments_bili_def import get_bili_comments, print_message, start_log
import pandas as pd
import os

# Give user parameters
url = 'https://www.bilibili.com/video_id/'
user_dir = r'C:\Users\Josin\AppData\Local\Google\Chrome\User Data\Profile 1'
comment_folder = r'..\..\CommentsFiles'
headless = True

# Set parameters
video_folder = r'..\..\VideoFiles'
keyword = 'VideoList_20260101-20260131'

# start log for mass processing
log = start_log()

# Loop video files from video folder
for video_file_name in os.listdir(video_folder):

    # Check filename start with keyword and end with CSV and
    if video_file_name.startswith(keyword) and video_file_name.endswith('CL.csv'):

        # Print message
        print_message(f'Start processing file {video_file_name}', log)
        # Get full directory for video file
        video_file_path = os.path.join(video_folder, video_file_name)
        # Read CSV file to dataframe object
        df = pd.read_csv(video_file_path, encoding='utf-8-sig')
        # Get video id to the list
        video_list = df.to_dict(orient='records')

        # Get video per iod from filename
        video_period = video_file_name.split('_')[1]
        # Prepare sub folder name
        sub_folder_name = f'Comments_{video_period}'
        # Join the path for comment sub folder
        comment_sub_folder = os.path.join(comment_folder, sub_folder_name)

        # Initial value
        i = -1
        # Loop video id from list
        for video_info in video_list:

            # Update index
            i += 1
            # Get video id & review clean counts
            video_id = video_info.get('bvid')
            review_cl = video_info.get('review_cl')

            # Check whether review clean already existing
            if review_cl and pd.notna(review_cl):
                # Print message
                print_message(f'Video id {video_id} existed review_cl {int(float(review_cl))} being passed', log)
                # Continue for next item
                continue

            # Print message
            print_message(f'Start processing video id {video_id}', log)
            # Get video url by replacing common chars from base url
            video_url = url.replace('video_id', str(video_id))
            # Call main function to get comments and return comment counts
            comment_exist, review_cl, comment_saved = get_bili_comments(
                # Key parameters
                url = video_url,
                user_dir = user_dir,
                folder = comment_sub_folder,
                headless = headless,
                browser_sleep = 8,
                click_sleep = 3,
                slip_sleep = 1
            )

            # Check whether video exist or not
            if not comment_exist:
                # Print message
                print_message(f'Comments not found for Video id {video_id}', log)
                # Continue for next
                continue
            # Else
            elif not comment_saved:
                # Print message
                print_message(f'Error during comment file saved for {video_id}', log)
                # Continue for next
                continue

            # Update comments count in DF
            df.loc[i, 'review_cl'] = review_cl
            # Print message
            print_message(f'Update review_cl {review_cl} for video id {video_id}', log)
            # Save to CSV file
            df.to_csv(video_file_path, encoding='utf-8-sig', index=False)
            # Print message
            print_message(f'Finish processing video id {video_id}', log)

        # Print message
        print_message(f'Finish processing file {video_file_name}', log)