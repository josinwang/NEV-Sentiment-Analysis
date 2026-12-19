# Import packages
import get_cars_dcd_def as dcd
from tqdm import tqdm
from datetime import datetime

# Key control parameters
log = True
headless = True
get_series = True
save_file = True
skip_exist_file = True

# Additional parameters
log_dir = r'..\..\Logs'
brands_dir = r'..\..\Data\CarBrands'
series_dir = r'..\..\Data\CarSeries'

# ===========================================================
# Main process: Login in -> Get brands -> Get Series -> Save
# ===========================================================

# Main def
def main():

    # Start log
    if log: dcd.start_log(log_dir)
    # Get brands list from browser
    brands_list = dcd.get_car_brands(headless, sleeptime=5)
    # Check save parameter
    if save_file and brands_list:
        # Save to CSV files
        dcd.save_file(brands_list, brands_dir, 'CarBrands')

    # Check series indicator
    if get_series:
        # Set initial value
        file_type, series_list = ('CarSeries', [])
        # Get timestamp
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # Loop brands list
        for brand in tqdm(brands_list, total=len(brands_list), desc=f"{timestamp}: Getting series"):
            # Check existing file
            if skip_exist_file and dcd.check_exist_file(series_dir, file_type, brand[0]):
                # Continue
                continue
            # Get series list
            series_list = dcd.get_car_series(brand[0], headless, sleeptime=1)
            # Check save parameter
            if save_file and series_list:
                # Save to CSV files
                dcd.save_file(series_list, series_dir, file_type, brand[0])

# Run main function
if __name__ == '__main__':
    # Run main
    main()