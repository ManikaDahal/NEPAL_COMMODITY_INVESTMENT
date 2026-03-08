# scrape_gold_silver.py
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import time

# -----------------------
# CONFIG
# -----------------------
gold_url = "https://silverpriceinnepal.com/gold-price-history.html"
silver_url = "https://silverpriceinnepal.com/silver-price-history.html"

# Selenium headless setup
options = Options()
options.add_argument("--headless")  # Run Chrome in background
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
driver = webdriver.Chrome(options=options)

def scrape_prices(url, tbody_id, price_col_name):
    driver.get(url)
    time.sleep(3)  # wait for JS to render the table

    soup = BeautifulSoup(driver.page_source, "html.parser")
    tbody = soup.find("tbody", id=tbody_id)
    rows = []

    for tr in tbody.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) >= 2:
            date = tds[0].text.strip()
            price_text = tds[1].text.strip().replace("NRs.", "").replace(",", "")
            try:
                price = float(price_text)
                rows.append([date, price])
            except:
                continue

    df = pd.DataFrame(rows, columns=["Date", price_col_name])
    return df

# -----------------------
# SCRAPE GOLD
# -----------------------
df_gold = scrape_prices(gold_url, "goldHistoryTable", "Gold_NPR")

# -----------------------
# SCRAPE SILVER
# -----------------------
df_silver = scrape_prices(silver_url, "silverHistoryTable", "Silver_NPR")

# -----------------------
# MERGE AND SAVE
# -----------------------
df = pd.merge(df_gold, df_silver, on="Date", how="outer")
df.sort_values("Date", ascending=False, inplace=True)
df = df.round(2)
df.to_csv("nepal_gold_silver.csv", index=False)
print("Saved Nepal gold + silver data → nepal_gold_silver.csv")

driver.quit()