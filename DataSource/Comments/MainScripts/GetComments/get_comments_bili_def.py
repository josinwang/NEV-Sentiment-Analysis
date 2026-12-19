# Import package and modules
from selenium import webdriver
from selenium.webdriver.common.by import By
from datetime import datetime
import time
import json
import csv
import re
import os
import logging

# Definition for getting Bilibili comments
def get_bili_comments(url, user_dir, folder, headless, browser_sleep=10, click_sleep=1, slip_sleep=1):
    # Initial value
    csv_file_lines = []
    comment_saved = False
    start_time = datetime.now()
    # Print message
    print_message(f'Browsing in {url}')
    # Start browser login in
    browser = login_in(url, user_dir, headless, browser_sleep)
    # Print message
    print_message('Clicking sort...')
    # Sort comments by time
    comment_exist = click_sort(browser, click_sleep)
    # Check video existing or not
    if comment_exist:
        # Print message
        print_message('Getting comments...')
        # Get comment list output
        csv_file_lines = get_comments(browser, slip_sleep)
        # Check total comments
        if len(csv_file_lines) > 0:
            # Print message
            print_message(f'Total {str(len(csv_file_lines))} comments fetched')
            # Print message
            print_message('Saving comments...')
            # Save to CSV file
            comment_saved = save_csv(browser, csv_file_lines, folder)
        # Else
        else:
            # Print message
            print_message(f'No comments fetched')
            # Reset parameter
            comment_exist = False
        # Print message
        print_message('Exit browser...')
        # Browser quit
        browser.quit()
        # Print info to console
        print_message(f'Total time: {str(datetime.now() - start_time)}')
    # Return variable
    return comment_exist, len(csv_file_lines), comment_saved

# Definition for log file print
def print_message(message, log=False):
    # Combine message
    full_message = f'{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}, {message}'
    # Print message to console
    print(full_message)
    # Check log indicator
    if log: logging.info(message)

# Definition for log file print
def start_log():
    # Set default log path
    log_dir = r'../../Logs'
    # Check whether folder path exist or not
    if not os.path.exists(log_dir):
        # Create folder if not exist
        os.makedirs(log_dir)
    # Get current timestamp
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    # Set full path of log file
    log_file_dir = os.path.join(log_dir, f'log_{timestamp}.txt')
    # Configure logging parameters
    logging.basicConfig(
        filename=log_file_dir,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filemode='a',  # Add new, not overwritten
        encoding='utf-8'
    )
    # Return log indicator
    return True

# Function for url login in
def login_in(url, user_dir, headless, sleeptime):
    # Setup Chrome options
    options = webdriver.ChromeOptions()
    # Check given user data directory parameter
    if user_dir != None:
        # Add user data to browser argument
        options.add_argument(f'user-data-dir={user_dir}')
    # Check headless parameter
    if headless:
        # Use headless attribute for browser
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        options.add_argument("--window-size=1920,1200")
    # options.page_load_strategy = 'eager'
    # Set capability for performance log trace
    options.set_capability('browserName', 'chrome')
    options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
    # Create browser instance
    browser = webdriver.Chrome(options=options)
    # Open url with max window
    browser.get(url)
    # Check headless parameter
    if not headless:
        # Maximize window
        browser.maximize_window()
    # Sleep for page loading
    time.sleep(sleeptime)
    # Return browser object
    return browser

# Click element to sort comment
def click_sort(browser, sleeptime):
    # Set initial value
    comment_exist = True
    # try, if failed probably video not existing anymore
    try:
        # Get comments area of web pages
        comments_area = browser.find_element(By.CSS_SELECTOR, '#commentapp > bili-comments')
        # Execute JS script to scroll into element
        browser.execute_script('arguments[0].scrollIntoView({behavior: "smooth", block: "center"});', comments_area)
        # Timesleep 1 sec
        time.sleep(sleeptime)
        # Get header area from comments area
        comments_header_area = comments_area.shadow_root.find_element(By.CSS_SELECTOR, '#header > bili-comments-header-renderer')
        # Timesleep
        time.sleep(sleeptime)
        # Try, in case have sorting area (not all video has sorting area
        try:
            # Get soring area
            comment_sort_area = comments_header_area.shadow_root.find_element(By.CSS_SELECTOR, '#navbar > #sort-actions > bili-text-button:nth-child(3)')
            # Release initial logs before click to new
            browser.get_log('performance')
            # Click sorting button - by latest time
            comment_sort_area.click()
            # Timesleep
            time.sleep(sleeptime)
        # Except logic
        except Exception as e:
            # Print message
            print_message('Not able to click sort by latest time')
            # Keep comment exist as True, in case fewer than 20 comments with no sort button.
            # comment_exist = False
    # Except logic
    except Exception as e:
        # Print message
        print_message('Video or comments not found')
        # Set comment exist
        comment_exist = False
    # Return status
    return comment_exist

# Slip page to the bottom
def slip_bottom(browser, sleeptime):
    # Slip to bottom of page and sleep
    browser.execute_script('window.scrollTo(0,document.body.scrollHeight)')
    # Hard time sleep
    time.sleep(sleeptime)

# Slip page to the top
def slip_top(browser, sleeptime):
    # Slip to top of page and sleep
    browser.execute_script('window.scrollBy(0, 0)')
    # Hard time sleep
    time.sleep(sleeptime)

# Get comment list from page element
def get_comments(browser,slip_sleep):
    # Fill initial value
    csv_file_lines = []
    # Loop for comment items
    while True:
        # Slip pages to bottom
        slip_bottom(browser, slip_sleep)
        # Fetch new comment lines
        bottom, comment_main_lines = get_comments_lines(browser)
        # Append new comment lines to CSV file line table
        csv_file_lines.extend(comment_main_lines)
        # Print counts of csv file lines
        print_message(f'Total {str(len(csv_file_lines))} comments fetched')
        # Check whether bottom triggered
        if bottom:
            # Leave loop
            break
    # Return comments lines
    return csv_file_lines

# Get comment lines from log
def get_comments_lines(browser):
    # Get latest logs from browser
    logs = browser.get_log('performance')
    # Fill initial value for comment line
    comment_main_lines = []
    # Fill initial value for end flag
    is_end = False
    # Loop log items
    for log in logs:
        # Get message attribute from log item
        message = json.loads(log.get('message')).get('message')
        # Check method of message as network connection
        if message.get('method') != 'Network.responseReceived':
            # Continue for next
            continue
        # Get parameters of message
        params = message.get('params')
        # Get url from parameters
        url = params.get('response').get('url')
        # Check url for comments API
        if '/x/v2/reply/wbi' in url:
            # Get request ID per API call
            requestId = params.get('requestId')
            # Try for url response
            try:
                # Get response details from request call
                response = browser.execute_cdp_cmd('Network.getResponseBody', {'requestId': requestId})
                # Get response body
                body = json.loads(response.get('body'))
                # Try for end flag
                try:
                    # Get parameter for end flag
                    is_end = body.get('data').get('cursor').get('is_end')
                # Exception handling
                except Exception as e:
                    # Set parameter for end
                    is_end = True
                    # Print message
                    print_message('Error to get response, set end flag!')
                    # break loop
                    break
            # Exception handling
            except Exception as e:
                # Continue
                continue
            # Get reply item list from body
            replies_main_lines = get_main_replies(body)
            # Append to comment lines list
            comment_main_lines.extend(replies_main_lines)
    # Return to next level
    return is_end, comment_main_lines

# Get body replies list
def get_main_replies(body):
    # Get reply list from response details
    replies = body.get('data').get('replies')
    # Fill initial value
    replies_main_lines = []
    # Loop each reply item
    for reply in replies:
        # Get reply content
        reply_content = get_reply_content(reply)
        # Append to CSV file line
        replies_main_lines.append(reply_content)
    # Return to next level
    return replies_main_lines

# Get reply content from network log
def get_reply_content(reply):
    # Get rpid
    rpid = reply.get('rpid')
    # Get comment timestamp
    ctime = reply.get('ctime')
    # Convert ctime with new format
    ctime_str = datetime.fromtimestamp(float(ctime)).strftime('%Y-%m-%d %H:%M:%S')
    # Get like counts
    like = reply.get('like')
    # Get username
    uname = reply.get('member').get('uname')
    # Get comment content
    message = reply.get('content').get('message')
    # Convert message to replace special chars
    message_str = message.replace('\n', ' ').replace('\r', '')
    # Collect reply content to dictionary
    reply_content = [rpid, ctime_str, like, uname, message_str]
    # Return reply content to list
    return reply_content

# Save comment lines to CSV file
def save_csv(browser, csv_file_lines, folder):
    # Set initial value
    comment_saved = False
    # Setup CSV file directory
    csv_file_dir = os.path.join(folder)
    # Check whether folder path exist or not
    if not os.path.exists(csv_file_dir):
        # Create folder if not exist
        os.makedirs(csv_file_dir)
    # Search video string from browser url
    video_search = re.search(r'(?:video/(BV.*?)/|bvid=(BV.*))', browser.current_url)
    # Get video ID from search string
    video_id = video_search.group(1) or video_search.group(2)
    # Check video ID
    if video_id:
        # Setup CSV file name
        csv_file_name = os.path.join(csv_file_dir, f'{video_id}.csv')
        # Create local csv file
        with open(csv_file_name, 'w', encoding='utf_8_sig', newline='') as f:
            # Create CSV writer object
            csv_writer = csv.writer(f)
            # Write columns to CSV file
            csv_writer.writerow(['rpid', 'time', 'like', 'user_name', 'message'])
            # Write comment list to CSV file line
            csv_writer.writerows(csv_file_lines)
        # Change parameter
        comment_saved = True
        # Print message
        print_message(f'Saved to CSV file {csv_file_name}')
    # Else
    else:
        print_message('Video ID is missing from URL')
    # Return parameter
    return comment_saved