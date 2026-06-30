"""
src/cleaner.py
-----------
Stage 2 of the pipeline: loads the raw scraped data (data/raw_data.csv),
cleans it, saves the result to data/cleaned_data.csv, AND writes both
the raw and cleaned tables into the SQLite database at database/books.db.

Cleaning steps performed:
    1. Load the raw CSV.
    2. Remove duplicate rows.
    3. Strip whitespace from text columns.
    4. Convert "Price" from text (e.g. "£51.77") into a float (51.77).
    5. Split "Availability" into an "In Stock" boolean and a "Stock Count" int.
    6. Convert "Rating" to a clean integer (1-5), dropping unparseable rows.
    7. Drop rows missing essential fields (e.g. no product name or price).
    8. Save the cleaned CSV and push both raw + cleaned data into SQLite.

HOW TO RUN (standalone):
    python src/cleaner.py
HOW TO RUN (full pipeline):
    python main.py
"""

import os
import re
import sys

import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
from src.logger import get_logger  # noqa: E402
from src.database import save_dataframe  # noqa: E402

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# FUNCTION: clean_price
# ---------------------------------------------------------------------------
def clean_price(price_text):
    """
    Converts a price string like '£51.77' into a float: 51.77
    Returns None if the price can't be parsed.
    """
    if pd.isna(price_text):
        return None

    # Remove everything that isn't a digit or decimal point: "£51.77" -> "51.77"
    numeric_text = re.sub(r"[^\d.]", "", str(price_text))

    try:
        return float(numeric_text)
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# FUNCTION: clean_availability
# ---------------------------------------------------------------------------
def clean_availability(availability_text):
    """
    Splits a string like 'In stock (22 available)' or 'Out of stock' into
    two structured fields:
        - in_stock (bool)
        - stock_count (int)

    Returns a tuple: (in_stock_bool, stock_count_int)
    """
    if pd.isna(availability_text):
        return False, 0

    text = str(availability_text)
    in_stock = "in stock" in text.lower()

    match = re.search(r"\((\d+)\s*available\)", text)
    stock_count = int(match.group(1)) if match else (1 if in_stock else 0)

    return in_stock, stock_count


# ---------------------------------------------------------------------------
# FUNCTION: clean_dataframe
# ---------------------------------------------------------------------------
def clean_dataframe(df):
    """
    Applies the full cleaning pipeline to a raw products DataFrame and
    returns the cleaned result. Kept separate from file I/O so it can be
    unit-tested or reused (e.g. from a notebook) without touching disk.
    """
    initial_count = len(df)

    # --- Remove exact duplicate rows ---
    df = df.drop_duplicates()
    after_dedup = len(df)
    if initial_count - after_dedup > 0:
        logger.info(f"Removed {initial_count - after_dedup} duplicate rows")

    # --- Strip whitespace from all text columns ---
    text_columns = df.select_dtypes(include=["object", "string"]).columns
    for col in text_columns:
        df[col] = df[col].astype(str).str.strip()

    # --- Clean Price into a numeric float column ---
    df["Price"] = df["Price"].apply(clean_price)
    missing_price = df["Price"].isna().sum()
    if missing_price:
        logger.warning(f"{missing_price} rows have an unparseable price and will be dropped")

    # --- Split Availability into "In Stock" and "Stock Count" ---
    availability_parsed = df["Availability"].apply(clean_availability)
    df["In Stock"] = availability_parsed.apply(lambda x: x[0])
    df["Stock Count"] = availability_parsed.apply(lambda x: x[1])

    # --- Clean Rating: must be a valid integer between 1 and 5 ---
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
    invalid_ratings = df["Rating"].isna().sum()
    if invalid_ratings:
        logger.warning(f"{invalid_ratings} rows have an invalid/missing rating and will be dropped")
    df = df.dropna(subset=["Rating"])
    df["Rating"] = df["Rating"].astype(int)

    # --- Drop rows missing essential fields ---
    df = df.dropna(subset=["Product Name", "Price"])
    df = df[df["Product Name"].str.lower() != "nan"]

    # --- Reset index after row removals ---
    df = df.reset_index(drop=True)

    final_count = len(df)
    logger.info(f"Cleaning summary: {initial_count} raw rows -> {final_count} cleaned rows "
                f"({initial_count - final_count} removed)")

    return df


# ---------------------------------------------------------------------------
# MAIN SCRIPT
# ---------------------------------------------------------------------------
def run_cleaner():
    """
    Orchestrates Stage 2: load raw CSV -> clean -> save cleaned CSV ->
    write both raw and cleaned tables to SQLite.

    Returns:
        pd.DataFrame: the cleaned data (also written to disk and SQLite).
    """
    config.ensure_directories()
    logger.info("=" * 60)
    logger.info("CLEANING STARTED")

    try:
        raw_df = pd.read_csv(config.RAW_DATA_PATH)
    except FileNotFoundError:
        logger.error(f"Raw data file not found at {config.RAW_DATA_PATH}. Run the scraper first.")
        raise

    logger.info(f"Loaded {len(raw_df)} raw rows from {config.RAW_DATA_PATH}")

    cleaned_df = clean_dataframe(raw_df)

    cleaned_df.to_csv(config.CLEANED_DATA_PATH, index=False, encoding="utf-8-sig")
    logger.info(f"Cleaned data saved to {config.CLEANED_DATA_PATH}")

    # Push both the raw and cleaned tables into SQLite so the database
    # always reflects the latest pipeline run.
    save_dataframe(raw_df, "products_raw")
    save_dataframe(cleaned_df, "products_cleaned")

    logger.info("CLEANING COMPLETED")
    logger.info("=" * 60)

    return cleaned_df


if __name__ == "__main__":
    run_cleaner()
