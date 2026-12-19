# Import defined modules from another PY file
from get_comments_bili_def import get_bili_comments

# Video url to get comments
url = 'https://www.bilibili.com/video/BV14xCUYaEmo/'      # 229 comments 05/31/2025
# url = 'https://www.bilibili.com/video/BV17w4m1i7WN/'      # 7916 comments on 11/30/2025
# url = 'https://www.bilibili.com/video/BV1SM6dYjE8U/'      # 24 comments 05/31/2025
# url = 'https://www.bilibili.com/video/BV1eTcdezEJi/'      # Video not existing anymore
# url = 'https://www.bilibili.com/video/BV17y5XzPEGH/'      # No comments existing
# url = 'https://www.bilibili.com/video/BV1TL5UzBEZC/'      # Comments fewer than 20 with no sort button

# Other default parameters
user_dir = r'C:\Users\Josin\AppData\Local\Google\Chrome\User Data\Profile 1'
folder = r'..\..\CommentsFiles'
headless = False

# Call main function to get comments
get_bili_comments(
    url = url,
    user_dir = user_dir,
    folder = folder,
    headless = headless,
    browser_sleep = 8,
    click_sleep = 3,
    slip_sleep = 1
)