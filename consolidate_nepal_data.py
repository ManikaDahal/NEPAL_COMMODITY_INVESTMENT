import pandas as pd
import nepali_datetime
from datetime import datetime

# 1. LOAD DATASETS
# Nepal Gold/Silver Rates (BS Dates)
nepal_rates = pd.read_csv("gold_silver_rates.csv")

# US Commodity Prices (AD Dates) - Skip the 2nd row which contains ticker symbols
us_commodities = pd.read_csv("commodities_usd.csv", skiprows=[1])

# USD to NPR Exchange Rates (AD Dates) - Skip the 2nd row which contains teaser metadata
exchange_rates = pd.read_csv("usd_npr_rate.csv", skiprows=[1])

# 1.1 CLEAN DATA (Ensure numeric types)
for col in ['Gold_USD', 'Silver_USD', 'Copper_USD', 'Platinum_USD']:
    us_commodities[col] = pd.to_numeric(us_commodities[col], errors='coerce')

exchange_rates['USD_NPR'] = pd.to_numeric(exchange_rates['USD_NPR'], errors='coerce')
nepal_rates['fine_gold'] = pd.to_numeric(nepal_rates['fine_gold'], errors='coerce')
nepal_rates['silver'] = pd.to_numeric(nepal_rates['silver'], errors='coerce')

# 2. DATE CONVERSION (BS -> AD)
# The BS date in gold_silver_rates.csv is in 'date' column with format 'YYYY-MonthName-DD'
# However, the file already has 'year', 'month' (in Nepali name), and 'day' columns.
# We'll map Nepali month names to numbers for nepali_datetime
month_map = {
    'Baisakh': 1, 'Jestha': 2, 'Ashad': 3, 'Shrawan': 4,
    'Bhadra': 5, 'Ashoj': 6, 'Kartik': 7, 'Mansir': 8,
    'Poush': 9, 'Magh': 10, 'Falgun': 11, 'Chaitra': 12
}

def bs_to_ad(row):
    try:
        y = int(row['year'])
        m = month_map[row['month']]
        d = int(row['day'])
        # Create Nepali datetime object
        bs_date = nepali_datetime.date(y, m, d)
        # Convert to English date (datetime.date)
        return bs_date.to_datetime_date()
    except Exception as e:
        return None

print("Converting Nepal dates (BS to AD)...")
nepal_rates['AD_Date'] = nepal_rates.apply(bs_to_ad, axis=1)

# Drop rows where date conversion failed
nepal_rates = nepal_rates.dropna(subset=['AD_Date'])
nepal_rates['AD_Date'] = pd.to_datetime(nepal_rates['AD_Date'])

# 3. PREPARE US DATA & EXCHANGE RATES
us_commodities['Date'] = pd.to_datetime(us_commodities['Date'])
exchange_rates['Date'] = pd.to_datetime(exchange_rates['Date'])

# Merge US commodities and Exchange rates on Date
us_data = pd.merge(us_commodities, exchange_rates, on="Date", how="inner")

# Fill missing values if any (using forward fill for continuous market prices)
us_data = us_data.ffill()

# 4. UNIT CONVERSION (USD/Foreign -> NPR/Nepal Units)
# Constants
TROY_OUNCE_TO_GRAM = 31.1035
POUND_TO_GRAM = 453.592
TOLA_TO_GRAM = 11.6638

# US Copper (HG=F) is in USD per Pound (lb)
# Local Copper is often expressed per Kg
us_data['Copper_NPR_per_Kg'] = (us_data['Copper_USD'] / POUND_TO_GRAM) * 1000 * us_data['USD_NPR']

# US Platinum (PL=F) is in USD per Troy Ounce (oz)
# Local Platinum usually follows precious metal units (Tola)
us_data['Platinum_NPR_per_Tola'] = (us_data['Platinum_USD'] / TROY_OUNCE_TO_GRAM) * TOLA_TO_GRAM * us_data['USD_NPR']

# 5. MERGE NEPAL AND US DATA
# Create a continuous date range for AD dates found in Nepal data to handle weekends/holidays
all_ad_dates = pd.date_range(start=nepal_rates['AD_Date'].min(), end=nepal_rates['AD_Date'].max())
full_ad_df = pd.DataFrame({'AD_Date': all_ad_dates})

# Join US data to this continuous range and forward fill missing (weekend) prices
us_data_full = pd.merge(full_ad_df, us_data, left_on='AD_Date', right_on='Date', how='left')
us_data_full = us_data_full.ffill().bfill()

# Merge Nepal rates with the filled US data
final_df = pd.merge(nepal_rates, us_data_full, on="AD_Date", how="left")

# Select requested columns:
# - date (original BS date)
# - fine_gold (Nepal Fine Gold)
# - silver (Nepal Silver)
# - Copper_NPR_per_Kg
# - Platinum_NPR_per_Tola
final_df = final_df[[
    'date', 'fine_gold', 'silver', 
    'Copper_NPR_per_Kg', 'Platinum_NPR_per_Tola'
]].rename(columns={
    'date': 'BS_Date',
    'fine_gold': 'Nepal_Gold_Fine_per_Tola',
    'silver': 'Nepal_Silver_per_Tola',
    'Copper_NPR_per_Kg': 'US_Copper_NPR_per_Kg',
    'Platinum_NPR_per_Tola': 'US_Platinum_NPR_per_Tola'
})

# Round for readability
final_df = final_df.round(2)

# Save result
final_df.to_csv("nepal_commodities_consolidated.csv", index=False)

print("Consolidation Complete → nepal_commodities_consolidated.csv")
print(final_df.head())
