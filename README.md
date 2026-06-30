# 📚 E-commerce Web Scraper and Data Analysis Dashboard

A production-quality, end-to-end data pipeline that scrapes 1,000 live product listings, stores them in both CSV and SQLite, cleans and validates the data, and generates eight analytical charts — built as a Data Analyst portfolio project demonstrating real-world scraping, data engineering, and analysis skills.

```
Scrape → Clean → SQLite → Analyze → Charts
```

Run the entire pipeline with a single command: `python main.py`

---

## 🎯 Project Overview

This project simulates a real client task: *"Collect competitor product data, store it reliably, and tell us what's selling, at what price, and how it's rated."*

It scrapes **[Books to Scrape](https://books.toscrape.com)** — a site built specifically for practicing web scraping legally — but the architecture (retry logic, logging, SQLite storage, modular pipeline) is exactly what you'd use against a real commercial site; only the CSS selectors in `src/scraper.py` would need to change.

---

## ✨ Features

- **Real scraping at scale** — 1,000 products across 50 catalogue pages, with pagination handled automatically
- **Resilient networking** — automatic retries (3 attempts, exponential backoff) and request timeouts on every HTTP call
- **Full logging** — every stage (scraping, cleaning, analysis) logs to both the console and `logs/project.log`
- **Dual storage** — data is saved to CSV *and* automatically loaded into a SQLite database (`database/books.db`)
- **Robust cleaning** — currency parsing, stock-count extraction, duplicate removal, missing-value handling
- **8 analytical charts** — category, pricing, and rating insights, all saved as PNGs
- **Centralized configuration** — every URL, path, and threshold lives in one `config.py` file
- **One-command pipeline** — `python main.py` runs the whole thing, with each stage isolated so a failure in one doesn't corrupt the others
- **GitHub-ready** — `.gitignore`, MIT `LICENSE`, `CONTRIBUTING.md` included

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| **Requests** | HTTP requests with retry/timeout handling |
| **BeautifulSoup** | HTML parsing and data extraction |
| **Pandas** | Data cleaning, transformation, aggregation |
| **Matplotlib** | Chart generation |
| **SQLite3** (standard library) | Persistent, queryable storage |
| **logging** (standard library) | Structured, leveled logs to file + console |
| **Power BI** *(optional)* | Interactive dashboard built on `cleaned_data.csv` |

---

## 🗂️ Folder Structure

```
WebScraperProject/
│
├── data/                      # CSV outputs (gitignored — regenerate by running the pipeline)
│   ├── raw_data.csv
│   └── cleaned_data.csv
│
├── database/                  # SQLite database (gitignored)
│   └── books.db
│
├── logs/                      # Pipeline execution logs (gitignored)
│   └── project.log
│
├── output/
│   └── charts/                 # 8 generated PNG charts (gitignored)
│
├── src/
│   ├── __init__.py
│   ├── scraper.py              # Stage 1: scrapes books.toscrape.com
│   ├── cleaner.py              # Stage 2: cleans data, writes CSV + SQLite
│   ├── analysis.py             # Stage 3: EDA + chart generation
│   ├── database.py             # SQLite read/write helper functions
│   └── logger.py                # Shared logging configuration
│
├── notebooks/                  # Optional space for exploratory Jupyter work
│
├── config.py                   # All settings: URLs, paths, timeouts, retries
├── main.py                     # Single entry point — runs the full pipeline
├── requirements.txt
├── .gitignore
├── LICENSE                     # MIT
├── CONTRIBUTING.md
└── README.md
```

---

## 📦 Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/WebScraperProject.git
cd WebScraperProject
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## ▶️ Usage

### Run the entire pipeline with one command
```bash
python main.py
```
This executes, in order: **scrape → clean → save to SQLite → analyze → generate charts**, logging progress to your terminal and to `logs/project.log`.

### Or run each stage independently
```bash
python src/scraper.py     # Stage 1: scrape ~1000 products -> data/raw_data.csv
python src/cleaner.py     # Stage 2: clean -> data/cleaned_data.csv + database/books.db
python src/analysis.py    # Stage 3: EDA + charts -> output/charts/
```
Running stages independently is useful while developing — e.g. you can re-run just `analysis.py` after tweaking a chart without re-scraping.

### Query the database directly
```python
import sqlite3
import pandas as pd

conn = sqlite3.connect("database/books.db")
df = pd.read_sql("SELECT * FROM products_cleaned WHERE Price < 20", conn)
print(df.head())
```

---

## 📁 What Each File Does

| File | Responsibility |
|---|---|
| `config.py` | Single source of truth for the target URL, HTTP headers, timeout/retry settings, and every file path used across the project. Also has `ensure_directories()`, which creates `data/`, `database/`, `logs/`, and `output/charts/` if they don't exist. |
| `src/logger.py` | Creates one consistently-formatted logger (timestamp, level, module name, message) that writes to both `logs/project.log` and the console. Every other script calls `get_logger(__name__)` to use it. |
| `src/database.py` | Wraps all SQLite operations (`save_dataframe`, `load_dataframe`). Centralizing this means the rest of the project doesn't need to know any SQL — it just passes a DataFrame and a table name. |
| `src/scraper.py` | Stage 1. Fetches all 50 catalogue pages, parses each product card with BeautifulSoup, visits each product's detail page to extract its category, and saves everything to `data/raw_data.csv`. Includes `fetch_with_retry()` for resilient networking. |
| `src/cleaner.py` | Stage 2. Loads the raw CSV, removes duplicates, converts price/rating/availability into proper numeric/boolean types, drops invalid rows, and saves the result to `data/cleaned_data.csv` **and** to SQLite (`products_raw` and `products_cleaned` tables). |
| `src/analysis.py` | Stage 3. Loads the cleaned data, logs summary statistics, and generates 8 charts into `output/charts/`. |
| `main.py` | Orchestrates all three stages in sequence, with isolated error handling per stage and a final summary of where every output file landed. |

---

## 🔧 Engineering Improvements in This Version

This is an upgrade of an earlier version of the project. Specifically:

1. **Real scraping only** — all dummy/sample data has been removed; `data/`, `database/`, `logs/`, and `output/charts/` start empty and are populated only by running the pipeline against the live site.
2. **Retry logic & timeouts** — every HTTP request now goes through `fetch_with_retry()`: 3 attempts, exponential backoff (2s, 4s, 6s), and a 10-second timeout per attempt, so a single slow or failed request can't hang or crash the scraper.
3. **Structured logging** — replaced ad-hoc `print()` statements with the `logging` module, writing leveled (INFO/WARNING/ERROR) timestamped logs to `logs/project.log` as well as the console.
4. **SQLite persistence** — `database/books.db` is created and populated automatically; both raw and cleaned tables are stored, so the data is queryable with SQL, not just available as flat files.
5. **Centralized configuration** — `config.py` removes hard-coded values from every script; changing the target site, timeout, or retry count now happens in one place.
6. **One-command pipeline** — `main.py` ties everything together with per-stage error isolation, so a failure in analysis doesn't make it look like scraping also failed.
7. **Expanded analysis** — grew from 4 charts to 8, adding a price histogram and three category-ranking charts (highest rated, cheapest, most expensive), with a minimum-sample-size guard so a category with one lucky 5-star book doesn't distort the rankings.
8. **GitHub readiness** — added `.gitignore`, MIT `LICENSE`, and `CONTRIBUTING.md`.

---

## 📊 Generated Charts

Running the pipeline produces 8 PNG charts in `output/charts/`:

| Chart | Insight |
|---|---|
| `top_categories.png` | Which categories have the most products |
| `average_price.png` | Average price per category |
| `rating_distribution.png` | Spread of products across 1–5 star ratings |
| `availability.png` | In-stock vs out-of-stock proportion |
| `price_histogram.png` | Overall price distribution across the catalogue |
| `highest_rated_categories.png` | Categories with the best average customer rating |
| `cheapest_categories.png` | Categories with the lowest average price |
| `most_expensive_categories.png` | Categories with the highest average price |

### 📷 Screenshots

*Add screenshots here after running the pipeline — drag the generated PNGs from `output/charts/` into this section, or embed them like:*

```markdown
![Top Categories](output/charts/top_categories.png)
![Price Histogram](output/charts/price_histogram.png)
```

---

## 📈 Power BI Dashboard

A Power BI dashboard built on `data/cleaned_data.csv` (or directly on `database/books.db` via Power BI's SQLite connector / ODBC driver) complements the Python charts with an interactive, client-facing view.

### Recommended Dashboard Layout

**Top row — KPI Cards**
- Total Products (Card visual, `COUNT(Product Name)`)
- Average Price (Card visual, `AVERAGE(Price)`, formatted as currency)
- Average Rating (Card visual, `AVERAGE(Rating)`)
- In-Stock % (Card visual, `AVERAGE(In Stock)` formatted as a percentage)

**Left panel — Slicers**
- Category (Slicer visual, multi-select list)
- Availability / In Stock (Slicer visual, toggle buttons)
- Price range (Slicer visual, between-style numeric slider)

**Main area — Visuals**
- **Bar chart:** Average Price by Category (sorted descending)
- **Bar chart:** Product Count by Category (Top 10)
- **Pie/Donut chart:** Availability breakdown (In Stock vs Out of Stock)
- **Column chart:** Rating Distribution (1–5 stars)
- **Histogram/Bar chart:** Price ranges (e.g. £0–10, £10–20, ... bucketed with a calculated column)
- **Scatter plot:** Price vs Rating, to spot whether higher-priced items trend higher or lower rated

### Suggested DAX Measures
```dax
Total Products = COUNTROWS(products_cleaned)
Average Price = AVERAGE(products_cleaned[Price])
Average Rating = AVERAGE(products_cleaned[Rating])
In Stock Percentage = DIVIDE(SUM(products_cleaned[In Stock]), [Total Products])
```

### Design Recommendations
- Use a consistent 2–3 color palette (e.g. the same blue/orange/green used in the Matplotlib charts) so the Python charts and Power BI dashboard feel like one cohesive deliverable.
- Put KPI cards at the top — clients and interviewers scan top-left to bottom-right; lead with the headline numbers.
- Keep slicers on the left in a single column so filtering doesn't crowd the visuals.
- Add a text box with a one-line dashboard title and the data source/date scraped, for credibility.
- Export a PDF or a few PNG screenshots of the finished dashboard into this repo (e.g. `output/powerbi_dashboard.png`) so the dashboard is visible to anyone browsing the GitHub repo without opening Power BI.

---

## 🔭 Future Improvements

- Add a `--pages N` CLI flag to `main.py` to scrape a subset of pages quickly during development/testing
- Add unit tests (`pytest`) for `clean_price()`, `clean_availability()`, and `parse_book_card()`
- Track price history over time by scraping on a schedule (cron) and appending timestamped snapshots to SQLite, enabling trend charts
- Add proxy/User-Agent rotation for scraping at larger scale against rate-limited sites
- Containerize with Docker for one-command, environment-independent execution
- Add a lightweight Streamlit or Flask dashboard as a free alternative/complement to Power BI

---

## 🧠 Skills Demonstrated

- Web scraping with pagination, HTML parsing, and multi-page data extraction
- Resilient networking: retries, exponential backoff, timeout handling, graceful degradation
- Production logging practices (structured, leveled, persisted)
- Relational data storage with SQLite (schema-free table creation from DataFrames)
- Data cleaning and validation: type conversion, deduplication, missing-value handling
- Exploratory Data Analysis with Pandas (`groupby`, `value_counts`, aggregation, filtering)
- Data visualization design with Matplotlib
- Clean, modular, configuration-driven Python project architecture (PEP8, docstrings, single-responsibility modules)
- Business intelligence dashboard design (Power BI: KPIs, slicers, DAX measures)
- Open-source project hygiene: licensing, contribution guidelines, `.gitignore` hygiene

---

## ⚖️ Ethical Scraping Note

This project scrapes **books.toscrape.com**, a site explicitly built for scraping practice with no restrictions. When scraping real commercial sites:
- Check the site's `robots.txt` and Terms of Service first
- Keep request delays and retry backoffs in place to avoid overloading servers
- Don't redistribute scraped content that's copyrighted or personal
- Prefer an official API where one exists

---

## 👤 Author

Built by **Paras** as a portfolio project for data analyst freelancing on Upwork.
