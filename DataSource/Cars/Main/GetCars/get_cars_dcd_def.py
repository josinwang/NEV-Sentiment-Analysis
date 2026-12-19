# Import packages
from functools import lru_cache
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from datetime import datetime
from selenium.webdriver.common.by import By
from pathlib import Path
import time
import json
import csv
import logging


# Default parameter
log = False
brands_url = 'https://www.dongchedi.com/auto/library-brand/x'
series_base_url = 'https://www.dongchedi.com/auto/library-brand/[ID]'
user_dir = r'C:\Users\Josin\AppData\Local\Google\Chrome\User Data\Profile 1'


# Definition for log file print
def start_log(log_dir):
    # Global variable
    global log
    # Get log path
    log_path = Path(log_dir)
    # Check whether path exist or not
    if not log_path.exists():
        # Create folder if not exist
        log_path.mkdir()
    # Get current timestamp
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    # Set full path of log file
    log_file = Path(log_path, f'log_{timestamp}.txt')
    # Configure logging parameters
    logging.basicConfig(
        # Key parameters
        filename=log_file,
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
    # print(f'{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}: {message}')
    # Check log parameter
    if log: logging.info(message)

# Definition to get local user agent
@lru_cache(maxsize=1)
def get_user_agent():
    # Prepare options with headless
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')
    # Start temporary browser
    browser = webdriver.Chrome(options=options)
    # Get user agent by execute JS from browser
    user_agent = browser.execute_script(r'return navigator.userAgent')
    # Leave temp browser
    browser.quit()
    # Replace headless Chrome to real Chrome
    user_agent = user_agent.replace('HeadlessChrome', 'Chrome')
    # Return user agent
    return user_agent


# Build car series page url
def build_series_url(base_url, brand_id):
    # Check base url
    if base_url and brand_id:
        # Get full url
        series_url = base_url.replace('[ID]', f'{brand_id}-0')
        # Return full url
        return series_url
    # Return None
    return None


# Function for url login in
def login_in(url, headless, pf_log=False, sleeptime=5):
    # Print message
    print_log(f'Start to login in {url}')
    # Setup Chrome options
    options = webdriver.ChromeOptions()
    # Add user data to browser argument
    options.add_argument(f'user-data-dir={user_dir}')
    # Check headless parameter
    if headless:
        # Use headless attribute for browser
        options.add_argument('--headless=new')  # New from Chrome 109
        options.add_argument('--disable-gpu')
        options.add_argument("--window-size=1920,1200")
        # Get local user agent
        user_agent = get_user_agent()
        options.add_argument(f'user-agent={user_agent}')
    # Check whether activate log
    if pf_log:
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


# Definition for get element node with driver wait
def get_node_by_id(browser, ID, timeout=10, retries=0):
    # Loop ranges for retry
    for attempt in range(1, retries+1):
        # Try
        try:
            # Get element node with driver wait conditions
            node = WebDriverWait(browser, timeout).until(
                # Add conditions for script node based on ID
                ec.presence_of_element_located((By.ID, ID))
            )
            # Return node
            return node
        # Exception handling
        except TimeoutError:
            # Check attempt times
            if attempt < retries+1:
                # Print error message
                print_log(f'Get node {ID} timeout, retry {attempt} / {retries} time...')
                # Refresh url
                browser.refresh()
                # Time sleep
                time.sleep(3)
            # Else
            else:
                # Print error message
                print_log(f'Get node {ID} failed due to timeout')
    # Return None
    return None


# Definition to get car brands
def get_car_brands(headless, sleeptime):
    # Get browser based on url
    browser = login_in(brands_url, headless, False, sleeptime)
    # Get script node
    script_node = get_node_by_id(browser, '__NEXT_DATA__', 10, 3)
    # Get HTML text within element node (DO NOT USE innerHTML)
    script_text = script_node.get_attribute('textContent')
    # Quit browser
    browser.quit()
    # Convert to dictionary format
    script_json = json.loads(str(script_text))
    # Get brand list from dictionary node
    brands_dict = script_json['props']['pageProps']['allBrands']['brand']
    # Get brands list based on dictory node
    brands_list = get_brand_info(brands_dict)
    # Return brands list
    return brands_list


# Def to get brand information list
def get_brand_info(brands_dict):
    # Set initial value
    brands_list = []
    # Loop all brand in the dict
    for brand in brands_dict:
        # Get brand ID
        brand_id = brand.get('info').get('brand_id')
        # Check brand ID exist or not
        if brand_id:
            # Fill additional brand fields
            brand_name = brand['info']['brand_name']
            pinyin = brand['info']['pinyin']
            business_status = brand['info']['business_status']
            on_sale_series_count = brand['info']['on_sale_series_count']
            # Append to the list
            brands_list.append(
                # List include all needed fields
                [brand_id, brand_name, pinyin, business_status, on_sale_series_count]
            )
    # Print message
    print_log(f'Total {str(len(brands_list))} car brands found from URL')
    # Return brand list
    return brands_list


# Definition to get car brands
def get_car_series(brand_id, headless, sleeptime):
    # Set initial value
    series_list = []
    # Prepare brand url
    series_url = build_series_url(series_base_url, brand_id)
    # Get browser based on url
    browser = login_in(series_url, headless, False, sleeptime)
    # Get script node
    script_node = get_node_by_id(browser, '__NEXT_DATA__', 10, 3)
    # Get text from element (DO NOT USE innerHTML)
    script_text = script_node.get_attribute('textContent')
    # Quit browser
    browser.quit()
    # Convert to dictionary format
    script_json = json.loads(str(script_text))
    # Get brand ID from node
    brand_id = script_json['props']['pageProps']['brandId']
    # Get brand list from dictionary node
    category_list = script_json['props']['pageProps']['brandInfo']['category_list']
    # Get brands list based on dictory node
    list_all = [key['list'] for key in category_list if key['category_code'] == 'all'][0]
    # Check all list
    if brand_id and list_all:
        # Get series info to the list
        series_list = get_series_info(brand_id, list_all)
    # Print message
    print_log(f'Total {str(len(series_list))} car series found for brand')
    # Return series list
    return series_list


# Definition for get series info
def get_series_info(brand_id, list):
    # Set initial value
    series_list = []
    # Loop item from list
    for item in list:
        # Get series ID from node
        series_id = item.get('info').get('series_id')
        # Check series ID exist or not
        if series_id:
            # Fill additional fields
            series_name = item['info']['series_name']
            sub_brand_id = item['info']['sub_brand_id']
            sub_brand_name = item['info']['sub_brand_name']
            business_status = item['info']['business_status']
            dcd_score = item['info']['dcd_score']
            official_price = item['info']['official_price']
            # Append to the list
            series_list.append([
                # Add necessary fields to the list
                series_id, series_name, brand_id, sub_brand_id, sub_brand_name,
                business_status, dcd_score, official_price
            ])
    # Return series list
    return series_list


# Definition to check existing file
def check_exist_file(file_dir, file_type, ID):
    # Get file path object
    file_path = Path(file_dir)
    # Set prefix
    file_prefix = f'{file_type}_{ID}_'
    # Get existing file from directory
    file = [
        # Loop all files from directory
        file for file in file_path.iterdir()
            # Check file prefix and end format
            if file.is_file() and file.name.startswith(file_prefix) and file.name.endswith('.csv')
    ]
    # Check result:
    if file:
        # File exists, print message
        print_log(f'File {str(file[0].name)} exists')
        # Return True
        return True
    # Return False
    return False


# Save video info list to CSV file
def save_file(file_lines, file_path, file_type, ID=None):
    # Check file lines
    if file_lines:
        # Setup CSV file directory
        file_path = Path(file_path)
        # Check whether path exit
        if not file_path.exists():
            # Create folder
            file_path.mkdir()
        # Prepare file prefix, name and full path
        file_prefix = f'{file_type}_{ID}' if ID else f'{file_type}'
        # Prepare file name and full path
        file_name = f'{file_prefix}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv'
        file_name_path = Path(file_path, file_name)
        # Set file header line
        file_header = []
        # Check file type - brand
        if 'brand' in file_type.lower():
            # Prepare file header
            file_header = [
                'brand_id', 'brand_name', 'pinyin',
                'business_status', 'on_sale_series_count'
            ]
        # Check file type - series
        elif 'series' in file_type.lower():
            # Prepare file header
            file_header = [
                'series_id', 'series_name', 'brand_id', 'sub_brand_id', 'sub_brand_name',
                'business_status', 'dcd_score', 'official_price'
            ]
        # Create local csv file
        with open(file_name_path, 'w', encoding='utf_8_sig', newline='') as f:
            # Create CSV writer object
            csv_writer = csv.writer(f)
            # Write header line to CSV file
            csv_writer.writerow(file_header)
            # Write comment list to CSV file line
            csv_writer.writerows(file_lines)
        # Print message
        print_log(f'File {str(file_name_path)} saved successfully')