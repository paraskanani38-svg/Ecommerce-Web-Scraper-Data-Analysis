"""
config.py
-----------
Central configuration file for the entire project.

Why this file exists:
    Instead of hard-coding URLs, file paths, timeouts, etc. inside every
    script, we define them once here and import them everywhere else.
    This is standard practice in production projects — it means changing
    a setting (e.g. switching to a different target site, or increasing
    the retry count) only requires editing ONE place, not five files.

Every other script in this project (scraper.py, cleaner.py, analysis.py,
main.py) imports its settings from this file.
"""

import os

# ---------------------------------------------------------------------------
# PROJECT ROOT
# ---------------------------------------------------------------------------
# os.path.dirname(__file__) gives the folder this config.py lives in.
# Since config.py sits at the project root, this IS the project root.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# SCRAPING TARGET
# ---------------------------------------------------------------------------
# The site we scrape. {} is replaced with the page number (1-50).
BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"

# books.toscrape.com displays 20 products per page across 50 pages = 1000 products.
TOTAL_PAGES = 50

# Mapping of the site's word-based star ratings to numeric values.
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}

# A realistic browser User-Agent. Sending no User-Agent (or an obvious bot
# one) makes a scraper much more likely to be blocked by real-world sites.
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


# ---------------------------------------------------------------------------
# NETWORK / RELIABILITY SETTINGS
# ---------------------------------------------------------------------------
REQUEST_TIMEOUT = 10        # seconds to wait for a server response before giving up
MAX_RETRIES = 3              # how many times to retry a failed request
RETRY_BACKOFF_SECONDS = 2    # base delay between retries (grows with each attempt)
REQUEST_DELAY = 0.15         # polite delay between successive requests, in seconds


# ---------------------------------------------------------------------------
# FILE / FOLDER PATHS
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_PATH = os.path.join(DATA_DIR, "raw_data.csv")
CLEANED_DATA_PATH = os.path.join(DATA_DIR, "cleaned_data.csv")

DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "books.db")

LOGS_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE_PATH = os.path.join(LOGS_DIR, "project.log")

OUTPUT_DIR = os.path.join(BASE_DIR, "output")
CHARTS_DIR = os.path.join(OUTPUT_DIR, "charts")


# ---------------------------------------------------------------------------
# CHART STYLING
# ---------------------------------------------------------------------------
PRIMARY_COLOR = "#2E86AB"
PALETTE = ["#2E86AB", "#F18F01", "#A23B72", "#3B1F2B", "#C73E1D", "#6A994E"]


def ensure_directories():
    """
    Creates every folder this project needs (data, database, logs,
    output/charts) if it doesn't already exist. Called once at the start
    of main.py so every script can safely assume its target folder exists.
    """
    for folder in (DATA_DIR, DATABASE_DIR, LOGS_DIR, OUTPUT_DIR, CHARTS_DIR):
        os.makedirs(folder, exist_ok=True)
