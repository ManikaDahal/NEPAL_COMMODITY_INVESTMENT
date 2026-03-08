import pandas as pd

df = pd.read_csv("commodities_npr_daily.csv")

print("First rows:")
print(df.head())

print("\nDataset info:")
print(df.info())

print("\nMissing values:")
print(df.isnull().sum())