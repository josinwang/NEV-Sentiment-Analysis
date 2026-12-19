# Import packages
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from datetime import datetime, time as dtime
from selenium.webdriver.common.by import By
import urllib.parse
import time
import json
import re
import os
import csv
import logging

# Log default parameter
log = False

# Definition for log file print
def start_log():
    # Global variable
    global log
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
        # Key parameters
        filename=log_file_dir,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filemode='a',  # Add new, not overwritten
        encoding='utf-8'
    )
    # Change log
    log = True

# Definition for log file print
def print_log(message):
    # Print message to console
    print(message)
    # Check log parameter
    if log: logging.info(message)

# Build Bilibili video search url
def build_search_url(base_url, keyword, start_date, end_date, order=None):
    # Encode keyword to url
    encoded_keyword = urllib.parse.quote(keyword)
    # Convert start and end date to internal
    start_ts = int(start_date.timestamp())
    end_ts = int(datetime.combine(end_date.date(),dtime(23,59,59)).timestamp())
    # Set dictionary for query parameters
    query_params = {
        "keyword": encoded_keyword,
        # "from_source": "webtop_search",
        # "spm_id_from": "333.1007",
        # "search_source": "5",
        "pubtime_begin_s": start_ts,
        "pubtime_end_s": end_ts,
    }
    # Check order parameter
    if order:
        # Add to query dictionary
        query_params['order'] = order
    # Convert query parameter to string
    query_string = "&".join(f"{k}={v}" for k, v in query_params.items())
    # Combine to complete url
    full_url = f"{base_url}?{query_string}"
    # Return full url
    return full_url

# Function for url login in
def login_in(url, user_dir, headless, sleeptime):
    # Setup Chrome options
    options = webdriver.ChromeOptions()
    # Check given user data directory parameter
    if user_dir:
        # Add user data to browser argument
        options.add_argument(f'user-data-dir={user_dir}')
    # Check headless parameter
    if headless:
        # Use headless attribute for browser
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        options.add_argument("--window-size=1920,1200")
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

# Definition for main function to get video
def get_videos(browser, from_date, to_date, click_sleep):
    # Video list
    video_list = []
    # Initial value
    cycle, cycle_video_count, page = (1, 0, 1)
    # Print message
    print_log('-' * 3 + '> ' + f'Start from cycle {str(cycle)}, max to 8 cycles')
    # Release logs from browser
    browser.get_log('performance')
    # First page, click search button to capture request for log
    get_search(browser, click_sleep)
    # loop to click next page
    while cycle <= 8:
        # Wait till document loading
        wait_dom_load(browser, 4*click_sleep)
        # Get video list from pages
        video_page_list = get_video_list(browser)
        # Check page list (Dirty or not)
        dirty_page, video_page_list = check_page_list(video_page_list, from_date, to_date)
        # Check dirty page indicator
        if dirty_page:
            # Print message
            print_log('-' * 4 + '> ' + f'Page {str(page)}: dirty page, refresh URL...')
            # Refresh the page by clicking search again
            get_search(browser, click_sleep)
            # Continue for next
            continue
        # Append video from page list to whole list
        page_video_count, video_list = append_videos(video_list, video_page_list)
        # Add to cycle video count
        cycle_video_count += page_video_count
        # Print message
        print_log('-' * 4 + '> ' + f'Page {str(page)}: {str(page_video_count)} videos added to list')
        # Get no more page and click next page
        no_more_page = click_next_page(browser, click_sleep)
        # Check no more page indicator as True
        if no_more_page:
            # Print message
            print_log('-' * 3 + '> ' + f'Cycle {str(cycle)}: Total {str(cycle_video_count)} videos added to list')
            # Check cycle video count, then break
            if cycle > 1 and cycle_video_count == 0: break
            # Start for another cycle
            cycle += 1
            # Reset cycle video count and page number
            cycle_video_count, page = (0, 1)
            # Click first page for another cycle
            click_first_page(browser, click_sleep)
        # Else, then add page number
        else: page += 1
    # Return CSV file line list
    return video_list

# Definition for main function to get video
def get_search(browser, click_sleep):
    # Fill CSS selector for search button
    # css_selector = '#i_cecream > div > div:nth-child(2) > div.search-header > div.search-input > div > div > div > button'
    # Fill CSS selector based on class of search button
    css_selector = 'button.search-button'
    # Get search button element
    search_button = browser.find_element(By.CSS_SELECTOR, css_selector)
    # Execute JS script to scroll into element
    browser.execute_script('arguments[0].scrollIntoView({behavior: "smooth", block: "center"})', search_button)
    # Wait till document loading
    wait_dom_load(browser, 4 * click_sleep)
    # Click next page button
    search_button.click()
    # Time sleep
    time.sleep(click_sleep+1)

# Definition for page document loading status
def wait_dom_load(browser, timeout=15):
    # Wait untill document status complete
    WebDriverWait(browser, timeout).until(
        # Check whether document DOM status is complete or not
        lambda d: d.execute_script("return document.readyState") == "complete"
    )

# Get video information from response body of request
def check_page_list(video_page_list, from_date, to_date):
    # Initialize video list
    dirty_page = False
    # Count of dirty video
    count = 0
    # Copy of video list
    video_page_list_new = video_page_list.copy()
    # Loop video in page list
    for video_info in video_page_list:
        # Get publish date
        pubdate = video_info[1]
        # Convert to datetime format
        pubdate = datetime.strptime(pubdate, '%Y-%m-%d %H:%M:%S')
        # Change time as 00/00/00
        pubdate = datetime.combine(pubdate.date(), dtime(00,00,00))
        # Check publish date
        if pubdate < from_date or pubdate > to_date:
            # Remove from video list
            video_page_list_new.remove(video_info)
            # Add to count
            count += 1
        # Check dirty video count
        if count >= 3:
            # This is dirty page list
            dirty_page = True
            # Break looping
            break
    # Return dirty page result
    return dirty_page, video_page_list_new

# Definition for video list append
def append_videos(video_list, video_page_list):
    # Set count value
    count = 0
    # Get sets of video ID from video list
    bvid_list = {video_info[0] for video_info in video_list}
    # Loop video info from page list
    for video_info in video_page_list:
        # Check whether bvid already existed
        if video_info[0] not in bvid_list:
            # Append to video list
            video_list.append(video_info)
            # Count number
            count += 1
    # Return count
    return count, video_list

# Click next page
def click_next_page(browser, sleeptime):
    # Set initial value
    no_more_page = True
    # Set CSS selector path for page buttons
    # css_selector = '#i_cecream > div > div:nth-child(2) > div.search-content > div > div > div.flex_center.mt_x50.mb_lg > div > div > button'
    # Set CSS selector path base on class of button
    css_selector = 'button.vui_pagenation--btn-side'
    # Get last element (next page button) of page buttons
    page_buttons = browser.find_elements(By.CSS_SELECTOR, css_selector)
    # Check page buttons
    if page_buttons:
        # Get last element (next page button) of page buttons
        last_page_button = page_buttons.pop()
        # Check last page button name and disabled attribute
        if last_page_button.text == '下一页' and last_page_button.get_attribute('disabled') is None:
            # Reset no more page indicator
            no_more_page = False
            # Execute JS script to scroll into element
            browser.execute_script('arguments[0].scrollIntoView({behavior: "smooth", block: "center"});', last_page_button)
            # Wait till document loading
            # wait_dom_load(browser, 4 * sleeptime)
            time.sleep(sleeptime)
            # Click next page button
            last_page_button.click()
            # Time sleep
            time.sleep(sleeptime)
    # Return no more page
    return no_more_page

# Click previous page
def click_first_page(browser, sleeptime):
    # Set CSS selector path for page buttons
    # css_selector = '#i_cecream > div > div:nth-child(2) > div.search-content > div > div > div.flex_center.mt_x50.mb_lg > div > div > button'
    # Set CSS selector path base on class of button
    css_selector = 'button.vui_pagenation--btn-num'
    # Get page buttons list
    page_buttons = browser.find_elements(By.CSS_SELECTOR, css_selector)
    # Check page buttons
    if page_buttons:
        # Get first element of page buttons
        first_page_button = page_buttons[0]
        # Check last page button name and disabled attribute
        if first_page_button.text == '1' and not first_page_button.get_attribute('disabled'):
            # Execute JS script to scroll into element
            browser.execute_script('arguments[0].scrollIntoView({behavior: "smooth", block: "center"});', first_page_button)
            # Wait till document loading
            # wait_dom_load(browser, 4 * sleeptime)
            time.sleep(sleeptime)
            # Click next page button
            first_page_button.click()
            # Time sleep
            time.sleep(sleeptime)

# Get video information list from log
def get_video_list(browser):
    # Get latest logs from browser
    logs = browser.get_log('performance')
    # Initialize main video list
    video_page_list = []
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
        if re.match('(.*?)x/web-interface/wbi/search/(.*?)search_type=video',url) :
            # Get request ID per API call
            requestId = params.get('requestId')
            # Try for url response
            try:
                # Get response details from request call
                response = browser.execute_cdp_cmd('Network.getResponseBody', {'requestId': requestId})
            # Exception handling
            except:
                # continue for next
                continue
            # Get response body
            body = json.loads(response.get('body'))
            # Get reply item list from body
            video_info_list = get_video_info(body)
            # Loop fetched video info list
            for video_info in video_info_list:
                # Check whether existing
                if video_info[0] not in {video[0] for video in video_page_list}:
                    # Append to video list
                    video_page_list.append(video_info)
    # Return to next level
    return video_page_list

# Get video information from response body of request
def get_video_info(body):
    # Initialize video list
    video_info_list = []
    # Get result list from body json
    results = body.get('data').get('result')
    # Check result is not None
    if results:
        # Loop each item for result list
        for result in results:
            # Get video basic information
            bvid = result.get('bvid')                       # Video ID
            pubdate = result.get('pubdate')                 # Publish Date
            play = result.get('play')                       # Play count
            like = result.get('like')                       # Like count
            review = result.get('review')                   # Review count
            danmaku = result.get('danmaku')                 # Danmu count
            favorites = result.get('favorites')             # Favorites count
            duration = result.get('duration')               # Video duration
            tag = result.get('tag')                         # Video tag
            authoer = result.get('author')                  # Author
            title = result.get('title')                     # Video title
            description = result.get('description')         # Video description
            # Replace special chars for video description
            title = title.replace('<em class="keyword">','').replace('</em>','')
            description = description.replace('\n', ' ').replace('\r', '')
            # Convert publish timestamp to date format
            pubdate = datetime.fromtimestamp(float(pubdate)).strftime('%Y-%m-%d %H:%M:%S')
            # Append to video information list
            video_info_list.append([bvid, pubdate, play, like, review, danmaku, favorites, duration, tag, authoer, title, description])
    # Return to main program
    return video_info_list

# Save video info list to CSV file
def save_csv(csv_file_lines, start_date, end_date, folder):
    # Setup CSV file directory
    csv_file_dir = str(os.getcwd()) + f'\\{folder}'
    # Check whether folder path exist or not
    if not os.path.exists(csv_file_dir):
        # Create folder if not exist
        os.makedirs(csv_file_dir)
    # Get start date & end date to filename
    date_start_end = (start_date.strftime('%Y%m%d') + '-'
                      + end_date.strftime('%Y%m%d') + '_'
                      + datetime.now().strftime('%Y%m%d%H%M%S'))
    # Setup CSV file name
    csv_file_name = os.path.join(csv_file_dir, f'VideoList_{date_start_end}.csv')
    # Create local csv file
    with open(csv_file_name, 'w', encoding='utf_8_sig', newline='') as f:
        # Create CSV writer object
        csv_writer = csv.writer(f)
        # Write header line to CSV file
        csv_writer.writerow(['bvid', 'pubdate', 'play', 'like', 'review', 'danmaku', 'favorites', 'duration', 'tag', 'authoer', 'title', 'description'])
        # Write comment list to CSV file line
        csv_writer.writerows(csv_file_lines)