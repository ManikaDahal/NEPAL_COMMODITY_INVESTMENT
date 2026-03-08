import pandas as pd

# Load datasets
commodities = pd.read_csv("commodities_usd.csv")
exchange = pd.read_csv("usd_npr_rate.csv")

# Convert Date columns
commodities['Date'] = pd.to_datetime(commodities['Date'])
exchange['Date'] = pd.to_datetime(exchange['Date'])

# Merge datasets
df = pd.merge(commodities, exchange, on="Date", how="left")

# Convert columns to numeric
cols = ['Gold_USD','Silver_USD','Copper_USD','Platinum_USD','USD_NPR']
for col in cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Fill missing exchange rate
df['USD_NPR'] = df['USD_NPR'].ffill()

# Conversion constants
TROY_OUNCE_TO_GRAM = 31.1035
POUND_TO_GRAM = 453.592

# Convert USD → NPR per gram
df['Gold_NPR_per_gram'] = (df['Gold_USD'] / TROY_OUNCE_TO_GRAM) * df['USD_NPR']
df['Silver_NPR_per_gram'] = (df['Silver_USD'] / TROY_OUNCE_TO_GRAM) * df['USD_NPR']
df['Platinum_NPR_per_gram'] = (df['Platinum_USD'] / TROY_OUNCE_TO_GRAM) * df['USD_NPR']
df['Copper_NPR_per_gram'] = (df['Copper_USD'] / POUND_TO_GRAM) * df['USD_NPR']

# Final dataset
final_df = df[['Date','Gold_NPR_per_gram','Silver_NPR_per_gram','Copper_NPR_per_gram','Platinum_NPR_per_gram']]

# Save file
final_df.iloc[:,1:] = final_df.iloc[:,1:].round(2)
final_df.to_csv("commodities_npr_daily.csv", index=False)

print("Converted commodity prices to NPR per gram → commodities_npr_daily.csv")
print(final_df.head())