import requests
import pandas as pd
from io import StringIO
import yfinance as yf
import datetime
import timegit 

# NSE CSV URL (Nifty 100 stocks)
url = 'https://www1.nseindia.com/content/indices/ind_nifty100list.csv'
headers = {
    'User-Agent': 'Mozilla/5.0',
    'Referer': 'https://www.nseindia.com/'
}

# Get CSV content
resp = requests.get(url, headers=headers)
resp.raise_for_status()

# Load CSV content with fallback engine
try:
    nifty_df = pd.read_csv(StringIO(resp.text), engine='python')  # safer for messy CSV
except Exception as e:
    print("❌ Error parsing CSV:", e)
    print("🔍 Raw response:", resp.text[:500])
    exit(1)

# Prepare symbols for Yahoo Finance
symbols = nifty_df['Symbol'].str.strip() + '.NS'
names = nifty_df['Company Name']

# Fetch market cap using yfinance
records = []
for symbol, name in zip(symbols, names):
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        mc = info.get('marketCap')
        if mc:
            records.append({
                'Name': name,
                'Market Cap (Cr)': round(mc / 1e7, 2)
            })
        time.sleep(0.2)  # respect API rate
    except Exception as e:
        print(f"⚠️ Failed for {symbol}: {e}")

# Sort and limit
out = pd.DataFrame(records).sort_values('Market Cap (Cr)', ascending=False).head(100)

# Save
today = datetime.datetime.now().strftime('%Y-%m-%d')
out.to_csv(f'data/top100/top_100_stocks_{today}.csv', index=False)

print("✅ Top 100 stocks by market cap saved.")
print(out.head())
