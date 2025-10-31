# google_stock_news_app.py
# Streamlit app to fetch Google News stock news from the last week
# Run: streamlit run google_stock_news_app.py

import subprocess, sys

# --- Auto-install required packages ---
for pkg in ["streamlit", "feedparser", "pandas", "python-dateutil", "requests"]:
    try:
        __import__(pkg if pkg != "python-dateutil" else "dateutil")
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

# --- Imports ---
import streamlit as st
import feedparser
import pandas as pd
from datetime import datetime, timedelta, timezone
from dateutil import parser as dateparser
import urllib.parse
import requests
import io

# --- Helper functions ---
def google_rss_url(query: str):
    return f"https://news.google.com/rss/search?q={urllib.parse.quote(query)}"

def fetch_feed(query):
    url = google_rss_url(query)
    resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    feed = feedparser.parse(resp.content)
    return feed.entries

def parse_entry(e):
    title = e.get("title", "")
    link = e.get("link", "")
    published = e.get("published", "")
    try:
        published_dt = dateparser.parse(published)
    except Exception:
        published_dt = None
    source = ""
    if " - " in title:
        parts = title.rsplit(" - ", 1)
        title, source = parts[0], parts[1]
    summary = e.get("summary", "")
    return {
        "title": title.strip(),
        "source": source.strip(),
        "link": link,
        "summary": summary,
        "published": published_dt
    }

def filter_last_week(df, days=7):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    return df[df["published"].notnull() & (df["published"] >= cutoff)]

# --- Streamlit UI ---
st.set_page_config(page_title="Google Stock News (Last Week)", layout="wide")
st.title("📰 Google Stock News — Last Week")

mode = st.radio("Choose Mode:", ["All Market News", "Search by Company/Ticker"])
keywords = st.text_input("Enter stock tickers or keywords (comma-separated):", "AAPL, Tesla, Nifty 50")
days = st.slider("Show news from last N days:", 1, 14, 7)
max_articles = st.slider("Max articles per query:", 5, 100, 50)

if st.button("Fetch News"):
    if mode == "All Market News":
        queries = ["stock market", "share market", "financial news", "Nifty 50", "Sensex"]
    else:
        queries = [k.strip() + " stock" for k in keywords.split(",") if k.s]()
