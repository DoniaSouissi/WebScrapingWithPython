"""Web scraping + analysis dashboard.   Run with:  streamlit run app.py"""
import re
import time
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from bs4 import BeautifulSoup

import ui

PRESETS = {
    "Tunisianet (laptops)": {
        "url": "https://www.tunisianet.com.tn/301-pc-portable-tunisie",
        "card": "article.product-miniature", "name": ".product-title a",
        "price": "span.price", "desc": "[itemprop='description']", "decimal": ",",
    },
    "Books to Scrape (practice site)": {
        "url": "https://books.toscrape.com/catalogue/page-{page}.html",
        "card": "article.product_pod", "name": "h3 a",
        "price": "p.price_color", "desc": "", "decimal": ".",
    },
    "Other website": {
        "url": "", "card": "", "name": "", "price": "", "desc": "", "decimal": ",",
    },
}


# ---------------------------------------------------------------- scraping
def allowed_by_robots(url):
    parts = urlsplit(url)
    response = requests.get(f"{parts.scheme}://{parts.netloc}/robots.txt", timeout=20)
    if response.status_code in (401, 403) or response.status_code >= 500:
        return False
    if response.status_code >= 400:  # no robots.txt
        return True
    rules = RobotFileParser()
    rules.parse(response.text.splitlines())
    return rules.can_fetch("*", url)


def page_url(url, page):
    """Use {page} if the URL has it, otherwise add ?page=N."""
    if "{page}" in url:
        return url.replace("{page}", str(page))
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query))
    query["page"] = str(page)
    return urlunsplit(parts._replace(query=urlencode(query)))


def text_of(card, selector):
    element = card.select_one(selector) if selector else None
    return element.get_text(" ", strip=True) if element else ""


def scrape(url, sel, max_pages, delay, progress):
    session, rows, seen = requests.Session(), [], set()
    for page in range(1, max_pages + 1):
        address = page_url(url, page)
        response = session.get(address, timeout=30)
        if response.status_code == 404 and page > 1:
            break
        response.raise_for_status()

        new = 0
        for card in BeautifulSoup(response.content, "html.parser").select(sel["card"]):
            title = card.select_one(sel["name"])
            if title is None:
                continue
            name = title.get("title") or title.get_text(" ", strip=True)
            link = title if title.name == "a" else card.select_one("a[href]")
            href = urljoin(address, link.get("href", "")) if link else ""
            price = text_of(card, sel["price"])
            key = href or (name, price)
            if key in seen:
                continue
            seen.add(key)
            rows.append({"name": name, "price": price,
                         "description": text_of(card, sel["desc"]), "url": href})
            new += 1

        progress.progress(page / max_pages, text=f"Page {page}: {len(rows)} products")
        if new == 0:
            break
        time.sleep(delay)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- cleaning
def parse_price(text, decimal):
    thousands = "." if decimal == "," else ","
    number = re.sub(r"[^\d.,]", "", str(text)).replace(thousands, "")
    match = re.search(r"\d+(?:[.,]\d+)?", number)
    return float(match.group().replace(",", ".")) if match else None


BRANDS = ["Lenovo", "HP", "Dell", "Asus", "Acer", "MSI", "Apple", "Gigabyte", "Samsung",
          "Huawei", "Infinix", "Chuwi", "BMAX", "Blackview", "Toshiba", "Microsoft", "Thomson"]

CPU_PATTERNS = [
    (r"Spark\s*N1X", "Nvidia Spark N1X"), (r"\bA1\d\s*Pro\b", "Apple A"),
    (r"Ultra\s*X?\s*([579])", "Core Ultra {}"), (r"\bi([3579])\b", "Core i{}"),
    (r"Core\s*([3579])\b", "Core {}"), (r"Ryzen\s*(?:AI\s*)?([3579])", "Ryzen {}"),
    (r"Celeron", "Celeron"), (r"Pentium", "Pentium"), (r"Athlon", "Athlon"),
    (r"\bN(?:95|97|100|150|200|305)\b", "Intel N-series"),
    (r"\bM[1-5]\b", "Apple M"), (r"Snapdragon", "Snapdragon"),
]


def search(pattern, text):
    return re.search(pattern, text, flags=re.IGNORECASE)


def get_brand(name):
    for brand in BRANDS:
        if search(rf"\b{brand}\b", name):
            return brand
    return "Other"


def get_cpu(name, description):
    part = search(r"Processeur\s*:?\s*([^,(]+)", description)
    for text in [name, part.group(1) if part else ""]:
        for pattern, label in CPU_PATTERNS:
            match = search(pattern, text)
            if match:
                return label.format(*match.groups())
    return "Other"


def get_ram(name, description):
    match = (search(r"Mémoire\s*:?\s*(\d+)\s*Go", description)
             or search(r"/\s*(\d+)\s*Go\b(?!\s*SSD)", name)
             or search(r"(\d+)\s*Go\b(?!\s*SSD)", name))
    return float(match.group(1)) if match else None


def get_storage(name, description):
    match = (search(r"(\d+)\s*(Go|To)\s*SSD", name)
             or search(r"(?:SSD|HDD|Disque)[^-]*?(\d+)\s*(Go|To)\b", description))
    if not match:
        return None
    return float(match.group(1)) * (1024 if match.group(2).lower() == "to" else 1)


def prepare(raw, decimal):
    df = raw.copy()
    df["description"] = df["description"].fillna("") if "description" in df else ""
    df["price_value"] = df["price"].apply(parse_price, decimal=decimal)
    df = df[df["price_value"] > 0].reset_index(drop=True)
    return df


def add_laptop_features(df):
    pairs = list(zip(df["name"], df["description"]))
    df["brand"] = df["name"].apply(get_brand)
    df["cpu"] = [get_cpu(n, d) for n, d in pairs]
    df["ram_gb"] = pd.Series([get_ram(n, d) for n, d in pairs], dtype=float)
    df["storage_gb"] = pd.Series([get_storage(n, d) for n, d in pairs], dtype=float)
    gpu = (df["name"] + " " + df["description"]).str.contains(
        r"\bRTX|\bGTX|\bMX\s?\d{3}|Radeon\s*RX", case=False, regex=True)
    df["dedicated_gpu"] = gpu & (df["cpu"] != "Nvidia Spark N1X")
    return df


# ---------------------------------------------------------------- dashboard
def median_chart(df, column, title):
    table = df.dropna(subset=[column]).groupby(column)["price_value"].agg(
        median="median", count="count").reset_index()
    table[column] = table[column].astype(str)
    figure = px.bar(table, x=column, y="median", hover_data=["count"], title=title,
                    color="median", color_continuous_scale=["#22d3ee", "#7c5cff", "#f472b6"])
    return figure.update_layout(coloraxis_showscale=False)


def dashboard(df, laptops):
    with st.container(key="filters"):
        left, right = st.columns(2)
        text = left.text_input("Search in product names")
        low, high = float(df["price_value"].min()), float(df["price_value"].max())
        if low < high:
            chosen = right.slider("Price range", low, high, (low, high))
            df = df[df["price_value"].between(*chosen)]
        if text:
            df = df[df["name"].str.contains(text, case=False, regex=False)]
        if laptops:
            brands = st.multiselect("Brands", sorted(df["brand"].unique()))
            if brands:
                df = df[df["brand"].isin(brands)]
    if df.empty:
        st.info("No product matches these filters.")
        return

    ui.kpis([("Products", len(df)), ("Median price", df["price_value"].median()),
             ("Cheapest", df["price_value"].min()), ("Most expensive", df["price_value"].max())])

    names = ["Overview"] + (["3D explorer", "Brands and specs"] if laptops else []) + ["Data"]
    view = st.segmented_control("View", names, default="Overview", label_visibility="collapsed") or "Overview"

    if view == "Overview":
        ui.chart(px.histogram(df, x="price_value", nbins=40, title="Price distribution",
                              color_discrete_sequence=ui.COLORS), height=430)

    elif view == "3D explorer":
        points = df.dropna(subset=["ram_gb", "storage_gb"])
        figure = px.scatter_3d(points, x="ram_gb", y="storage_gb", z="price_value", color="brand",
                               hover_name="name", title="RAM, storage and price (drag to rotate)",
                               color_discrete_sequence=px.colors.qualitative.Vivid)
        figure.update_traces(marker=dict(size=4, opacity=0.85))
        figure.update_scenes(xaxis_title="RAM (GB)", yaxis_title="Storage (GB)", zaxis_title="Price")
        figure.update_scenes(aspectmode="cube", camera=dict(eye=dict(x=1.5, y=1.5, z=0.9)))
        ui.chart(figure, height=640)

    elif view == "Brands and specs":
        left, right = st.columns(2)
        counts = df["brand"].value_counts().reset_index()
        ui.chart(px.pie(counts, names="brand", values="count", hole=0.62, title="Share of listings").update_traces(textposition="inside"), left)
        ui.chart(median_chart(df, "brand", "Median price per brand"), right)
        ui.chart(median_chart(df, "ram_gb", "Median price by RAM (GB)"), left)
        ui.chart(median_chart(df, "storage_gb", "Median price by storage (GB)"), right)
        ui.chart(median_chart(df, "cpu", "Median price by processor"), left)
        ui.chart(px.box(df, x="dedicated_gpu", y="price_value", color="dedicated_gpu",
                        title="Dedicated graphics card"), right)

    else:
        st.dataframe(df, column_config={"url": st.column_config.LinkColumn("url")})
        st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           "products.csv", "text/csv")


# ---------------------------------------------------------------- interface
st.set_page_config(page_title="Price Scope", page_icon="💠", layout="wide")
ui.header()

with st.sidebar:
    source = st.radio("Data source", ["Scrape a website", "Load a CSV file"])
    preset_name = st.selectbox("Website", list(PRESETS))
    preset = PRESETS[preset_name]
    decimal = st.selectbox("Decimal separator in prices", [",", "."],
                           index=[",", "."].index(preset["decimal"]), key=f"dec_{preset_name}")

    if source == "Scrape a website":
        url = st.text_input("URL of the product list", preset["url"], key=f"url_{preset_name}")
        with st.expander("CSS selectors", expanded=preset_name == "Other website"):
            sel = {key: st.text_input(label, preset[key], key=f"{key}_{preset_name}")
                   for key, label in [("card", "One product block"), ("name", "Name"),
                                      ("price", "Price"), ("desc", "Description (optional)")]}
        max_pages = st.number_input("Maximum pages", 1, 100, 3)
        delay = st.slider("Seconds between pages", 1.0, 5.0, 1.5)
        start = st.button("Start scraping", type="primary")
    else:
        uploaded = st.file_uploader("CSV with name and price columns", type="csv")

if source == "Scrape a website" and start:
    st.session_state.pop("raw", None)
    if not url.startswith(("http://", "https://")) or not all(sel[k] for k in ("card", "name", "price")):
        st.error("Enter a full URL and the product, name and price selectors.")
    else:
        try:
            if not allowed_by_robots(page_url(url, 1)):
                st.error("This site's robots.txt does not allow scraping this page.")
            else:
                raw = scrape(url, sel, int(max_pages), delay, st.progress(0.0))
                if raw.empty:
                    st.warning("No products found. Check the selectors. Some sites load "
                               "products with JavaScript, which this app cannot read.")
                else:
                    st.session_state["raw"] = raw
        except (requests.RequestException, ValueError) as error:
            st.error(f"Could not scrape: {error}")
        except Exception as error:  # e.g. an invalid CSS selector
            st.error(f"Scraping failed, check the selectors: {error}")
elif source == "Load a CSV file" and uploaded:
    raw = pd.read_csv(uploaded)
    if {"name", "price"} <= set(raw.columns):
        st.session_state["raw"] = raw
    else:
        st.error("The file needs 'name' and 'price' columns.")

if "raw" in st.session_state:
    data = prepare(st.session_state["raw"], decimal)
    if data.empty:
        st.warning("No readable prices. Check the price selector.")
    else:
        laptops = st.checkbox("Laptop analysis (brand, processor, RAM, storage)",
                              value=data["name"].str.contains("portable|laptop|macbook", case=False).mean() > 0.5)
        if laptops:
            data = add_laptop_features(data)
        dashboard(data, laptops)
else:
    st.info("Choose a source in the sidebar to start.")
