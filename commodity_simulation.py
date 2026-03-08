import pandas as pd

# Load daily NPR commodity prices
df = pd.read_csv("commodities_npr_daily.csv")
df['Date'] = pd.to_datetime(df['Date'])
df.set_index('Date', inplace=True)

# Resample to monthly average
monthly = df.resample('ME').mean()  # month end average

# Commodities list
commodities = [
    'Gold_NPR_per_gram',
    'Silver_NPR_per_gram',
    'Copper_NPR_per_gram',
    'Platinum_NPR_per_gram'
]

# Initialize portfolio and units bought columns as floats
for c in commodities:
    monthly[f"{c.split('_')[0]}_Portfolio"] = 0.0
    monthly[f"{c.split('_')[0]}_Units_Bought"] = 0.0

monthly['Total_Portfolio'] = 0.0

# Monthly fixed investment
monthly_investment = 5000

# Total units held
units = {c: 0.0 for c in commodities}

# Simulation month by month
for i, row in monthly.iterrows():
    total = 0.0
    for c in commodities:
        price = row[c]

        if pd.isna(price) or price <= 0:
            continue

        # Units bought this month
        units_bought = monthly_investment / price
        units[c] += units_bought

        # Record units bought
        monthly.loc[i, f"{c.split('_')[0]}_Units_Bought"] = round(units_bought, 4)

        # Portfolio value
        value = units[c] * price
        monthly.loc[i, f"{c.split('_')[0]}_Portfolio"] = round(value, 2)

        total += value

    monthly.loc[i, 'Total_Portfolio'] = round(total, 2)

# Round all numeric columns to 2 decimals
monthly = monthly.round(2)

# Save CSV
monthly.reset_index(inplace=True)
monthly.to_csv("commodities_npr_portfolio.csv", index=False)

# Calculate totals for summary
total_invested = monthly_investment * len(monthly) * len(commodities)
total_portfolio_value = monthly['Total_Portfolio'].iloc[-1]
total_gain = total_portfolio_value - total_invested

# Total units held per commodity
total_units_summary = {c.split('_')[0]: round(units[c], 4) for c in commodities}

# Save summary to text file
with open("portfolio_summary.txt", "w") as f:
    f.write("===== Portfolio Summary =====\n")
    f.write(f"Total Invested: NPR {total_invested:.2f}\n")
    f.write(f"Total Portfolio Value: NPR {total_portfolio_value:.2f}\n")
    f.write(f"Total Gain: NPR {total_gain:.2f}\n\n")
    f.write("Total Units Held:\n")
    for commodity, total_units in total_units_summary.items():
        f.write(f"{commodity}: {total_units}\n")

print("CSV saved → commodities_npr_portfolio.csv")
print("Summary saved → portfolio_summary.txt")