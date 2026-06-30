"""
src/analysis.py
-----------
Stage 3 of the pipeline: loads the cleaned data, performs Exploratory
Data Analysis (EDA), and generates 8 charts into output/charts/:

    1. top_categories.png          - categories with the most products
    2. average_price.png           - average price per category
    3. rating_distribution.png     - count of products per star rating
    4. availability.png            - in-stock vs out-of-stock split
    5. price_histogram.png         - distribution of prices across all products
    6. highest_rated_categories.png - categories with the best average rating
    7. cheapest_categories.png     - categories with the lowest average price
    8. most_expensive_categories.png - categories with the highest average price

HOW TO RUN (standalone):
    python src/analysis.py
HOW TO RUN (full pipeline):
    python main.py
"""

import os
import sys

import pandas as pd
import matplotlib.pyplot as plt

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
from src.logger import get_logger  # noqa: E402

logger = get_logger(__name__)

# Minimum number of products a category needs before it's included in
# "average price" / "average rating" rankings -- avoids a category with
# just 1 product dominating a "cheapest" or "highest rated" chart.
MIN_PRODUCTS_PER_CATEGORY = 3


# ---------------------------------------------------------------------------
# FUNCTION: log_summary
# ---------------------------------------------------------------------------
def log_summary(df):
    """Logs basic exploratory statistics."""
    logger.info(f"Total products: {len(df)}")
    logger.info(f"Number of categories: {df['Category'].nunique()}")
    logger.info(f"Average price: £{df['Price'].mean():.2f}")
    logger.info(f"Price range: £{df['Price'].min():.2f} - £{df['Price'].max():.2f}")
    logger.info(f"Average rating: {df['Rating'].mean():.2f} / 5")
    logger.info(f"Products in stock: {df['In Stock'].sum()} ({df['In Stock'].mean() * 100:.1f}%)")


# ---------------------------------------------------------------------------
# Shared helper: save the current matplotlib figure and close it
# ---------------------------------------------------------------------------
def save_chart(filename):
    """Saves the currently active matplotlib figure to output/charts/ and closes it."""
    output_path = os.path.join(config.CHARTS_DIR, filename)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()  # free memory and prevent charts from overlapping each other
    logger.info(f"Saved chart: {output_path}")


# ---------------------------------------------------------------------------
# CHART 1: Top Categories by Product Count
# ---------------------------------------------------------------------------
def chart_top_categories(df, top_n=10):
    category_counts = df["Category"].value_counts().head(top_n)

    plt.figure(figsize=(10, 6))
    category_counts.plot(kind="bar", color=config.PRIMARY_COLOR)
    plt.title(f"Top {top_n} Categories by Number of Products", fontsize=14, fontweight="bold")
    plt.xlabel("Category")
    plt.ylabel("Number of Products")
    plt.xticks(rotation=45, ha="right")
    save_chart("top_categories.png")


# ---------------------------------------------------------------------------
# CHART 2: Average Price by Category
# ---------------------------------------------------------------------------
def chart_average_price(df, top_n=10):
    top_categories = df["Category"].value_counts().head(top_n).index
    avg_price = (
        df[df["Category"].isin(top_categories)]
        .groupby("Category")["Price"]
        .mean()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(10, 6))
    avg_price.plot(kind="bar", color=config.PALETTE[1])
    plt.title("Average Price by Category (Top 10 Most Stocked Categories)", fontsize=14, fontweight="bold")
    plt.xlabel("Category")
    plt.ylabel("Average Price (£)")
    plt.xticks(rotation=45, ha="right")
    save_chart("average_price.png")


# ---------------------------------------------------------------------------
# CHART 3: Rating Distribution
# ---------------------------------------------------------------------------
def chart_rating_distribution(df):
    rating_counts = df["Rating"].value_counts().sort_index()

    plt.figure(figsize=(8, 6))
    rating_counts.plot(kind="bar", color=config.PALETTE[2])
    plt.title("Product Rating Distribution", fontsize=14, fontweight="bold")
    plt.xlabel("Star Rating")
    plt.ylabel("Number of Products")
    plt.xticks(rotation=0)
    save_chart("rating_distribution.png")


# ---------------------------------------------------------------------------
# CHART 4: Availability
# ---------------------------------------------------------------------------
def chart_availability(df):
    availability_counts = df["In Stock"].value_counts()
    labels = ["In Stock" if val else "Out of Stock" for val in availability_counts.index]

    plt.figure(figsize=(7, 7))
    plt.pie(
        availability_counts,
        labels=labels,
        autopct="%1.1f%%",
        colors=[config.PALETTE[5], config.PALETTE[4]],
        startangle=90,
    )
    plt.title("Product Availability", fontsize=14, fontweight="bold")
    save_chart("availability.png")


# ---------------------------------------------------------------------------
# CHART 5: Price Histogram
# ---------------------------------------------------------------------------
def chart_price_histogram(df):
    """Shows how prices are distributed across the whole catalogue (e.g. is
    the site mostly budget items, mid-range, or premium?)."""
    plt.figure(figsize=(10, 6))
    plt.hist(df["Price"], bins=20, color=config.PRIMARY_COLOR, edgecolor="white")
    plt.title("Price Distribution Across All Products", fontsize=14, fontweight="bold")
    plt.xlabel("Price (£)")
    plt.ylabel("Number of Products")
    save_chart("price_histogram.png")


# ---------------------------------------------------------------------------
# CHART 6: Highest Rated Categories
# ---------------------------------------------------------------------------
def chart_highest_rated_categories(df, top_n=10):
    """Categories with the best average customer rating (3+ products only,
    to avoid a single 5-star book skewing the result)."""
    category_sizes = df["Category"].value_counts()
    eligible_categories = category_sizes[category_sizes >= MIN_PRODUCTS_PER_CATEGORY].index

    avg_rating = (
        df[df["Category"].isin(eligible_categories)]
        .groupby("Category")["Rating"]
        .mean()
        .sort_values(ascending=False)
        .head(top_n)
    )

    plt.figure(figsize=(10, 6))
    avg_rating.plot(kind="bar", color=config.PALETTE[3])
    plt.title(f"Top {top_n} Highest Rated Categories (Avg Rating)", fontsize=14, fontweight="bold")
    plt.xlabel("Category")
    plt.ylabel("Average Rating (out of 5)")
    plt.ylim(0, 5)
    plt.xticks(rotation=45, ha="right")
    save_chart("highest_rated_categories.png")


# ---------------------------------------------------------------------------
# CHART 7: Cheapest Categories
# ---------------------------------------------------------------------------
def chart_cheapest_categories(df, top_n=10):
    """Categories with the lowest average price (3+ products only)."""
    category_sizes = df["Category"].value_counts()
    eligible_categories = category_sizes[category_sizes >= MIN_PRODUCTS_PER_CATEGORY].index

    avg_price = (
        df[df["Category"].isin(eligible_categories)]
        .groupby("Category")["Price"]
        .mean()
        .sort_values(ascending=True)
        .head(top_n)
    )

    plt.figure(figsize=(10, 6))
    avg_price.plot(kind="bar", color=config.PALETTE[5])
    plt.title(f"Top {top_n} Cheapest Categories (Avg Price)", fontsize=14, fontweight="bold")
    plt.xlabel("Category")
    plt.ylabel("Average Price (£)")
    plt.xticks(rotation=45, ha="right")
    save_chart("cheapest_categories.png")


# ---------------------------------------------------------------------------
# CHART 8: Most Expensive Categories
# ---------------------------------------------------------------------------
def chart_most_expensive_categories(df, top_n=10):
    """Categories with the highest average price (3+ products only)."""
    category_sizes = df["Category"].value_counts()
    eligible_categories = category_sizes[category_sizes >= MIN_PRODUCTS_PER_CATEGORY].index

    avg_price = (
        df[df["Category"].isin(eligible_categories)]
        .groupby("Category")["Price"]
        .mean()
        .sort_values(ascending=False)
        .head(top_n)
    )

    plt.figure(figsize=(10, 6))
    avg_price.plot(kind="bar", color=config.PALETTE[4])
    plt.title(f"Top {top_n} Most Expensive Categories (Avg Price)", fontsize=14, fontweight="bold")
    plt.xlabel("Category")
    plt.ylabel("Average Price (£)")
    plt.xticks(rotation=45, ha="right")
    save_chart("most_expensive_categories.png")


# ---------------------------------------------------------------------------
# MAIN SCRIPT
# ---------------------------------------------------------------------------
def run_analysis():
    """
    Orchestrates Stage 3: load cleaned data -> log summary stats ->
    generate all 8 charts into output/charts/.
    """
    config.ensure_directories()
    logger.info("=" * 60)
    logger.info("ANALYSIS STARTED")

    try:
        df = pd.read_csv(config.CLEANED_DATA_PATH)
    except FileNotFoundError:
        logger.error(f"Cleaned data file not found at {config.CLEANED_DATA_PATH}. Run the cleaner first.")
        raise

    logger.info(f"Loaded {len(df)} cleaned rows for analysis")
    log_summary(df)

    chart_top_categories(df)
    chart_average_price(df)
    chart_rating_distribution(df)
    chart_availability(df)
    chart_price_histogram(df)
    chart_highest_rated_categories(df)
    chart_cheapest_categories(df)
    chart_most_expensive_categories(df)

    logger.info("ANALYSIS COMPLETED")
    logger.info("=" * 60)


if __name__ == "__main__":
    run_analysis()
