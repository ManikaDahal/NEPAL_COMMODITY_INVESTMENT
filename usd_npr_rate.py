import yfinance as yf
import pandas as pd

start_date = "2006-01-01"
end_date = "2026-03-05"

print("Downloading USD/NPR historical data...")

data = yf.download("NPR=X", start=start_date, end=end_date)

# Use closing exchange rate
df = data[['Close']].rename(columns={'Close': 'USD_NPR'})

df.index.name = "Date"
df.reset_index(inplace=True)
df['USD_NPR'] = df['USD_NPR'].round(2)
df.to_csv("usd_npr_rate.csv", index=False)

print("Saved exchange rate → usd_npr_rate.csv")
print(df.head())
print(df.tail())