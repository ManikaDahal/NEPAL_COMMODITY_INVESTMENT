import pandas as pd

df = pd.read_csv("commodities_npr_daily.csv")

df['Date'] = pd.to_datetime(df['Date'])

# set date as index
df = df.set_index('Date')

# monthly average prices
monthly = df.resample('ME').mean()

monthly.reset_index(inplace=True)
monthly=monthly.round(2)

monthly.to_csv("commodities_npr_monthly.csv", index=False)

print("Monthly prices saved → commodities_npr_monthly.csv")
print(monthly.head())