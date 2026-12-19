# Import packages
from get_videos_bili_def import start_log, print_log, build_search_url, login_in, get_videos, save_csv
from datetime import datetime, timedelta

# Input parameters for video comments scrapping
base_url = 'https://search.bilibili.com/video'
keyword = '#新能源汽车'
start_date = '2026-02-01'
end_date = '2026-02-28'
days = 1    # At least for 1

# Default user parameters
user_dir = r'C:\Users\Josin\AppData\Local\Google\Chrome\User Data\Profile 1'
order = None
folder = 'VideoFiles'
headless = True
log = True

# Start log
if log: start_log()
# Print parameters
print_log(f'Keyword: {keyword}, Start: {start_date}, End: {end_date}')

# Get current time stamp
start_time = datetime.now()
# Print message for start
print_log(f'Start on: {start_time.strftime("%Y-%m-%d %H:%M:%S")}')

# Convert start date and end date to internal datetime format
start_date = datetime.strptime(start_date, "%Y-%m-%d")
end_date = datetime.strptime(end_date, "%Y-%m-%d")

# Set initial value
csv_file_lines = []
from_date_n = start_date

# Loop date between start and end
while from_date_n <= end_date:

    # Fill from date & to date based on interval
    from_date = from_date_n
    # Calculate to date
    to_date = from_date + timedelta(days = (days-1) if days >= 1 else 0)
    # Check to date with end date
    to_date = end_date if to_date > end_date else to_date
    # Calculate new from date
    from_date_n += timedelta(days=days if days >= 0 else 0)

    # Print message
    print_log('-' * 2 + '> ' + f'Start search videos from {from_date.strftime('%Y-%m-%d')} to {to_date.strftime('%Y-%m-%d')}')
    # Get Bilibili video search url based on parameters
    search_url = build_search_url(base_url, keyword, from_date, to_date, order)
    # Start browser login in based on search url
    browser = login_in(search_url, user_dir, headless,5)
    # Get video list from search result
    video_list = get_videos(browser, from_date, to_date,3)

    # Extend to CSV file lines
    csv_file_lines.extend(video_list)
    # Save to CSV files
    save_csv(video_list, from_date, to_date, folder)
    # Browser quit
    browser.quit()

    # Print information to console log
    print_log(
        # Key parameters
        '-' * 2 + '> ' +
        'Finish from: ' + f'{from_date.strftime('%Y-%m-%d')}, ' +
        'To: ' + f'{to_date.strftime('%Y-%m-%d')}, ' +
        'Search result: '+ f'{str(len(video_list))}, ' +
        'Total count: ' + f'{str(len(csv_file_lines))}'
    )

# Save to CSV files
save_csv(csv_file_lines, start_date, end_date, folder)

# Print message for finish time and total running time
print_log(f'Finish on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
print_log('Total time:' + str(datetime.now() - start_time))
