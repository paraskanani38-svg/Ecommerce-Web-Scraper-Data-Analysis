"""
main.py
-----------
Single entry point for the entire project.

Running:
    python main.py

executes the full pipeline in order:
    1. Scraping   (src/scraper.py)   -> data/raw_data.csv
    2. Cleaning   (src/cleaner.py)   -> data/cleaned_data.csv + SQLite tables
    3. Analysis   (src/analysis.py)  -> output/charts/*.png

Each stage is wrapped in its own try/except so that, for example, a chart
rendering issue in Stage 3 doesn't make it look like the whole pipeline
(including the successfully-scraped and cleaned data) failed.
"""

import sys
import time

import config
from src.logger import get_logger
from src.scraper import run_scraper
from src.cleaner import run_cleaner
from src.analysis import run_analysis

logger = get_logger(__name__)


def main():
    config.ensure_directories()

    start_time = time.time()
    logger.info("#" * 60)
    logger.info("PIPELINE STARTED: Scrape -> Clean -> SQLite -> Analyze")
    logger.info("#" * 60)

    # --- Stage 1: Scraping ---
    try:
        raw_df = run_scraper()
        if raw_df is None or raw_df.empty:
            logger.error("No data was scraped. Stopping pipeline before cleaning/analysis.")
            sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline stopped: scraping failed with an unexpected error: {e}")
        sys.exit(1)

    # --- Stage 2: Cleaning + SQLite ---
    try:
        run_cleaner()
    except Exception as e:
        logger.error(f"Pipeline stopped: cleaning failed with an unexpected error: {e}")
        sys.exit(1)

    # --- Stage 3: Analysis + Charts ---
    try:
        run_analysis()
    except Exception as e:
        logger.error(f"Pipeline stopped: analysis failed with an unexpected error: {e}")
        sys.exit(1)

    elapsed = time.time() - start_time
    logger.info("#" * 60)
    logger.info(f"PIPELINE COMPLETED SUCCESSFULLY in {elapsed:.1f} seconds")
    logger.info(f"  - Raw data:     {config.RAW_DATA_PATH}")
    logger.info(f"  - Cleaned data: {config.CLEANED_DATA_PATH}")
    logger.info(f"  - Database:     {config.DATABASE_PATH}")
    logger.info(f"  - Charts:       {config.CHARTS_DIR}")
    logger.info(f"  - Logs:         {config.LOG_FILE_PATH}")
    logger.info("#" * 60)


if __name__ == "__main__":
    main()
