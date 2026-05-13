import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMAGE_DIR = os.path.join(BASE_DIR, "images")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)

TOP250_URL = "https://movie.douban.com/top250"
DETAIL_URL = "https://movie.douban.com/subject/1292052/"

ANTI_SPIDER_CONFIG = {
    "enable_proxy": False,
    "proxy_pool": [],
    "delay_range": (3, 7),
    "max_retries": 3,
    "timeout": 10,
    "enable_random_ua": True,
}

SELENIUM_CONFIG = {
    "headless": True,
    "implicit_wait": 10,
    "page_load_timeout": 20,
}