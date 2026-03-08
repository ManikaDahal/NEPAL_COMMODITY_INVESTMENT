import pandas as pd
import yfinance as yf

# 20 years range
start_date = '2006-01-01'
end_date = '2026-03-05'

commodities = {
    'Gold': 'GC=F',
    'Silver': 'SI=F',
    'Copper': 'HG=F',
    'Platinum': 'PL=F'
}

all_data = pd.DataFrame()

for name, ticker in commodities.items():
    print(f"Downloading {name} data...")

    data = yf.download(ticker, start=start_date, end=end_date)

    # Use Adj Close if exists else Close
    if 'Adj Close' in data.columns:
        price_col = 'Adj Close'
    elif 'Close' in data.columns:
        price_col = 'Close'
    else:
        raise ValueError(f"No Close column found for {ticker}")

    data = data[[price_col]].rename(columns={price_col: f'{name}_USD'})

    if all_data.empty:
        all_data = data
    else:
        all_data = all_data.join(data)

# --- Fix Missing Values ---
# forward fill missing prices
all_data = all_data.ffill()

# Optional: backward fill if earliest rows still empty
all_data = all_data.bfill()

# Format dataframe
all_data.index.name = 'Date'
all_data.reset_index(inplace=True)

# Save
all_data = all_data.round(2)
all_data.to_csv('commodities_usd.csv', index=False)

print("Saved cleaned commodity prices → commodities_usd.csv")