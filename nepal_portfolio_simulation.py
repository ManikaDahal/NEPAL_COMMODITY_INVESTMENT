import pandas as pd
# 1. LOAD CONSOLIDATED DATA
df = pd.read_csv("nepal_commodities_consolidated.csv")

# 2. AGGREGATE TO MONTHLY AVERAGES (BS Calendar)
# Extract Year and Month from BS_Date (format: YYYY-MonthName-DD)
def extract_bs_month(date_str):
    parts = date_str.split('-')
    return f"{parts[0]}-{parts[1]}"

df['BS_Month'] = df['BS_Date'].apply(extract_bs_month)

# Group by BS_Month to get average prices for that month
monthly_prices = df.groupby('BS_Month').agg({
    'Nepal_Gold_Fine_per_Tola': 'mean',
    'Nepal_Silver_per_Tola': 'mean',
    'US_Copper_NPR_per_Kg': 'mean',
    'US_Platinum_NPR_per_Tola': 'mean'
}).reset_index()

# Sort by month (simple string sort works because format is YYYY-MonthName, but better to preserve original order)
# We'll use the first occurrence order from the original dataframe to keep timeline correct
order = df['BS_Month'].unique()
monthly_prices['BS_Month'] = pd.Categorical(monthly_prices['BS_Month'], categories=order, ordered=True)
monthly_prices = monthly_prices.sort_values('BS_Month')

# 3. SIMULATION SETUP
MONTHLY_INVESTMENT_PER_COMMODITY = 5000

commodities = [
    'Nepal_Gold_Fine_per_Tola',
    'Nepal_Silver_per_Tola',
    'US_Copper_NPR_per_Kg',
    'US_Platinum_NPR_per_Tola'
]

# Trackers
units_held = {c: 0.0 for c in commodities}
total_invested = {c: 0.0 for c in commodities}

results = []

# 4. RUN SIMULATION
for _, row in monthly_prices.iterrows():
    month_data = {'BS_Month': row['BS_Month']}
    month_total_value = 0.0
    
    for c in commodities:
        price = row[c]
        if pd.isna(price) or price <= 0:
            # Handle cases where data might be missing for a specific month
            month_data[f"{c}_Units_Bought"] = 0.0
            month_data[f"{c}_Portfolio_Value"] = units_held[c] * 0 # Stay same as before basically
            continue
            
        # 1. Invest monthly amount
        units_bought = MONTHLY_INVESTMENT_PER_COMMODITY / price
        units_held[c] += units_bought
        total_invested[c] += MONTHLY_INVESTMENT_PER_COMMODITY
        
        # 2. Record this month's stats
        month_data[f"{c}_Mean_Price"] = round(price, 2)
        month_data[f"{c}_Units_Bought"] = round(units_bought, 4)
        current_value = units_held[c] * price
        month_data[f"{c}_Portfolio_Value"] = round(current_value, 2)
        
        month_total_value += current_value
        
    month_data['Total_Portfolio_Value'] = round(month_total_value, 2)
    results.append(month_data)

# Convert results to DataFrame
portfolio_df = pd.DataFrame(results)

# 5. CALCULATE FINAL RESULTS & SUMMARY
final_portfolio_csv = "nepal_investment_portfolio.csv"
portfolio_df.to_csv(final_portfolio_csv, index=False)

total_investment_all = sum(total_invested.values())
final_value_all = portfolio_df['Total_Portfolio_Value'].iloc[-1]
net_profit_loss = final_value_all - total_investment_all
profit_percentage = (net_profit_loss / total_investment_all) * 100

summary_text = f"""===== NEPAL COMMODITY PORTFOLIO SUMMARY =====
Timeframe: {monthly_prices['BS_Month'].iloc[0]} to {monthly_prices['BS_Month'].iloc[-1]}
Monthly Investment: NPR {MONTHLY_INVESTMENT_PER_COMMODITY} per commodity (Total {MONTHLY_INVESTMENT_PER_COMMODITY * 4}/mo)

TOTAL INVESTED: NPR {total_investment_all:,.2f}
FINAL PORTFOLIO VALUE: NPR {final_value_all:,.2f}
NET PROFIT/LOSS: NPR {net_profit_loss:,.2f} ({profit_percentage:.2f}%)

PER COMMODITY BREAKDOWN:
"""

for c in commodities:
    inv = total_invested[c]
    price_now = monthly_prices[c].iloc[-1]
    val = units_held[c] * price_now
    u_held = units_held[c]
    p_l = val - inv
    perc = (p_l / inv) * 100
    
    # Determine unit type
    u_type = "Tola" if "per_Tola" in c else "Kg"
    
    summary_text += f"- {c.replace('_', ' ')}: NPR {val:,.2f} (Profit: {perc:+.2f}%) | Total held: {u_held:.4f} {u_type}\n"

with open("nepal_portfolio_summary.txt", "w") as f:
    f.write(summary_text)

print("Simulation Complete!")
print(f"Data saved to: {final_portfolio_csv}")
print(f"Summary saved to: nepal_portfolio_summary.txt")
print("\nQuick Summary:")
print(summary_text)
