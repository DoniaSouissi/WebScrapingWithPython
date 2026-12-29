# Price Scope: web scraping with Python for data analysis

Course: Decision Support Information Systems
Author: Donia Souissi

## Overview
This project collects laptop listings from [Tunisianet](https://www.tunisianet.com.tn/301-pc-portable-tunisie),
cleans them, analyses what is related to price, and presents the results in an interactive dashboard.
It helps a buyer compare the market before choosing a laptop.

## Architecture

    Website ──► Scraping ──► Cleaning ──► Feature extraction ──► Analysis ──► Dashboard
                requests     pandas       regular expressions    pandas       Streamlit
                BeautifulSoup                                    matplotlib   Plotly

## Project structure

    .
    ├── .streamlit/config.toml        dashboard theme
    ├── app.py                        scraping, cleaning and dashboard
    ├── ui.py                         visual design
    ├── requirements.txt
    ├── laptop_price_analysis.ipynb   analysis with interpretations
    ├── laptops_raw.csv               scraped data
    └── laptops_clean.csv             cleaned data

## Installation

    python -m venv .venv
    .venv\Scripts\Activate.ps1        # Windows
    source .venv/bin/activate         # macOS / Linux
    pip install -r requirements.txt
    pip install matplotlib ipykernel  # only needed for the notebook

## Usage

**Dashboard**

    streamlit run app.py

Choose **Load a CSV file** and select `laptops_raw.csv`, or choose **Scrape a website** to collect new data.

**Notebook:** open `laptop_price_analysis.ipynb` and click **Run All**. It reloads `laptops_raw.csv`
if the file is present; otherwise it scrapes the website again.

## Features
- Scraping with pagination, a delay between pages and, in the dashboard, a `robots.txt` check
- Presets for Tunisianet and Books to Scrape, custom CSS selectors for other websites
- Filters by name, price and brand
- Price distribution, brand and specification charts, 3D explorer
- CSV export

## Main results (data of 27 December 2026)
- 841 listings collected, 838 with a price
- Median price: 3,359 DT (from 1,079 to 28,759 DT)
- RAM (0.80) and storage (0.75) have the strongest correlation with price
- Asus, Lenovo and HP are the most listed brands
- Median price with a dedicated graphics card is 1,520 DT higher than without

## Limitations
- One shop at one date, so not the whole Tunisian market
- Listed prices, not actual sales
- Product variants and packs appear as separate listings
- Text patterns can misread unusual descriptions
- Websites that load products with JavaScript are not supported
- Correlation does not prove causation