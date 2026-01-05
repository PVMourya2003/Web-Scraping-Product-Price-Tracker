import time
import pandas as pd
import requests
def scrape_flipkart(category,url):
    """
    Dummy scraper logic (replace with real scraping code)
    """
    response = requests.get(url, timeout=10)
    time.sleep(2)
    return {
        "category": category,
        "product": "Sample Product",
        "price": 999
    }

def save_data(data):
    df = pd.DataFrame(data)
    df.to_csv("flipkart_prices.csv", index=False)
    return "flipkart_prices.csv"