"""
src/scraper.py
-----------
Scrapes real, live product data from https://books.toscrape.com.

This is Stage 1 of the pipeline: Scrape -> Clean -> SQLite -> Analyze.

It collects all 1000 products (50 pages x 20 books) and saves them to
data/raw_data.csv. For each product we extract:
    - Product Name
    - Price
    - Rating
    - Category
    - Availability
    - Product URL

Reliability features:
    - Retry logic: up to MAX_RETRIES attempts per request, with
      exponential backoff, before giving up on a page.
    - Timeout handling: every request fails fast instead of hanging
      forever if the server doesn't respond.
    - Graceful error handling: a failed page is logged and skipped
      rather than crashing the whole scrape.
    - Full logging to logs/project.log and the console.

HOW TO RUN (standalone):
    python src/scraper.py
HOW TO RUN (full pipeline):
    python main.py
"""

import os
import sys
import time

import requests
from bs4 import BeautifulSoup
import pandas as pd
from requests.exceptions import RequestException, Timeout, ConnectionError

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
from src.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# FUNCTION: fetch_with_retry
# ---------------------------------------------------------------------------
def fetch_with_retry(url, max_retries=config.MAX_RETRIES):
    """
    Downloads a URL with automatic retries and timeout handling.

    Why this matters: real-world scraping fails sometimes -- a slow server,
    a dropped connection, a temporary block. Instead of crashing the whole
    script on the first hiccup, we retry up to `max_retries` times with an
    increasing delay between attempts (exponential backoff), and only give
    up after that.

    Args:
        url (str): the page to fetch.
        max_retries (int): how many attempts before giving up.

    Returns:
        requests.Response on success, or None if every attempt failed.
    """
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, headers=config.HEADERS, timeout=config.REQUEST_TIMEOUT)
            response.raise_for_status()  # raises an exception for 4xx/5xx status codes
            return response

        except Timeout:
            logger.warning(f"Timeout on attempt {attempt}/{max_retries} for {url}")
        except ConnectionError:
            logger.warning(f"Connection error on attempt {attempt}/{max_retries} for {url}")
        except RequestException as e:
            logger.warning(f"Request failed on attempt {attempt}/{max_retries} for {url}: {e}")

        if attempt < max_retries:
            backoff = config.RETRY_BACKOFF_SECONDS * attempt  # 2s, 4s, 6s...
            logger.info(f"Retrying in {backoff} seconds...")
            time.sleep(backoff)

    logger.error(f"Giving up on {url} after {max_retries} failed attempts")
    return None


# ---------------------------------------------------------------------------
# FUNCTION: get_soup
# ---------------------------------------------------------------------------
def get_soup(url):
    """
    Fetches a URL (with retries) and returns a BeautifulSoup object for
    parsing, or None if the page could not be downloaded at all.
    """
    response = fetch_with_retry(url)
    if response is None:
        return None
    return BeautifulSoup(response.text, "html.parser")


# ---------------------------------------------------------------------------
# FUNCTION: extract_category
# ---------------------------------------------------------------------------
def extract_category(product_url):
    """
    Each book's category (e.g. 'Travel', 'Mystery') only appears on its
    individual product page, inside the breadcrumb navigation:
        Home > Books > <Category> > "Book Title"
    This function visits that page and pulls out the category name.

    Returns "Unknown" if the page fails to load or the breadcrumb is
    missing, so one bad product page never crashes the whole scrape.
    """
    soup = get_soup(product_url)
    if soup is None:
        return "Unknown"

    breadcrumb = soup.select("ul.breadcrumb li a")
    if len(breadcrumb) >= 3:
        return breadcrumb[2].get_text(strip=True)
    return "Unknown"


# ---------------------------------------------------------------------------
# FUNCTION: parse_book_card
# ---------------------------------------------------------------------------
def parse_book_card(card):
    """
    Extracts all fields for a single book from its <article class="product_pod">
    HTML element on a catalogue listing page.

    Returns a dictionary with the book's data, or None if a required field
    is missing/unparseable (so the caller can skip a malformed entry
    instead of crashing).
    """
    try:
        # --- Product Name ---
        # The full title lives in the "title" attribute (the visible text
        # is truncated with "..." for long titles).
        name = card.h3.a["title"]

        # --- Price ---
        # Raw text, e.g. "£51.77". Numeric conversion happens in cleaner.py.
        price_text = card.select_one("p.price_color").get_text(strip=True)

        # --- Rating ---
        # Stored as a CSS class, e.g. class="star-rating Three"
        rating_classes = card.select_one("p.star-rating")["class"]
        rating_word = rating_classes[1]
        rating = config.RATING_MAP.get(rating_word, None)

        # --- Availability ---
        availability = card.select_one("p.instock.availability").get_text(strip=True)

        # --- Product URL ---
        # The href is relative; build the full clickable URL.
        relative_url = card.h3.a["href"]
        product_url = "https://books.toscrape.com/catalogue/" + relative_url.replace("../../../", "")

        # --- Category ---
        # Requires a second request to the product's own page.
        category = extract_category(product_url)
        time.sleep(config.REQUEST_DELAY)  # polite pause between requests

        return {
            "Product Name": name,
            "Price": price_text,
            "Rating": rating,
            "Category": category,
            "Availability": availability,
            "Product URL": product_url,
        }

    except (AttributeError, KeyError, TypeError) as e:
        # AttributeError/KeyError typically mean the HTML structure didn't
        # match what we expected for this card -- log it and skip it.
        logger.warning(f"Skipped a malformed product card: {e}")
        return None


# ---------------------------------------------------------------------------
# FUNCTION: scrape_page
# ---------------------------------------------------------------------------
def scrape_page(page_number):
    """
    Scrapes a single catalogue page (up to 20 books) and returns a list
    of dictionaries -- one per successfully parsed book.
    """
    url = config.BASE_URL.format(page_number)
    soup = get_soup(url)

    if soup is None:
        logger.error(f"Page {page_number} could not be downloaded -- skipping.")
        return []

    book_cards = soup.select("article.product_pod")
    page_data = []

    for card in book_cards:
        book = parse_book_card(card)
        if book is not None:
            page_data.append(book)

    logger.info(f"Page {page_number}/{config.TOTAL_PAGES} downloaded -- {len(page_data)} products extracted")
    return page_data


# ---------------------------------------------------------------------------
# MAIN SCRIPT
# ---------------------------------------------------------------------------
def run_scraper():
    """
    Orchestrates the full scrape: loops through every catalogue page,
    collects every product, and saves the result to data/raw_data.csv.

    Returns:
        pd.DataFrame: the raw scraped data (also written to disk).
    """
    config.ensure_directories()
    logger.info("=" * 60)
    logger.info("SCRAPING STARTED")
    logger.info(f"Target: {config.BASE_URL.format('N')} | Pages: {config.TOTAL_PAGES}")

    all_books = []

    for page in range(1, config.TOTAL_PAGES + 1):
        page_books = scrape_page(page)
        all_books.extend(page_books)
        time.sleep(config.REQUEST_DELAY)

    df = pd.DataFrame(all_books)

    if df.empty:
        logger.error("Scraping finished but no products were collected. Check your internet connection.")
        return df

    df.to_csv(config.RAW_DATA_PATH, index=False, encoding="utf-8-sig")
    logger.info(f"RECORDS SAVED: {len(df)} products written to {config.RAW_DATA_PATH}")
    logger.info("SCRAPING COMPLETED")
    logger.info("=" * 60)

    return df


if __name__ == "__main__":
    run_scraper()
