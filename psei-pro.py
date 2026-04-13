import requests
import time
from datetime import datetime

# --- CONFIGURATION ---
# Set your alert thresholds here
LOWER_LIMIT = 6100.0
UPPER_LIMIT = 6650.0

# ANSI Color Codes for the terminal
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
RESET = '\033[0m'

def get_data():
    """Fetches real-time PSEi data from Yahoo Finance API."""
    url = "https://query1.finance.yahoo.com/v8/finance/chart/PSEI.PS?interval=1m&range=1d"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        
        # Accessing the metadata block for the most stable price points
        result = data['chart']['result'][0]
        meta = result['meta']
        
        current_price = meta.get('regularMarketPrice')
        prev_close = meta.get('previousClose')
        
        # Handle cases where the API might return None during market off-hours
        if current_price is None:
            return None, "Market Data Offline"
            
        change = current_price - prev_close if prev_close else 0
        return current_price, change
        
    except Exception as e:
        return None, str(e)

def main():
    print(f"{YELLOW}--- PSEi Visual Alert Monitor ---{RESET}")
    print(f"Monitoring Range: {LOWER_LIMIT} - {UPPER_LIMIT}")
    print("Press Ctrl+C to exit\n")
    
    while True:
        price, change = get_data()
        now = datetime.now().strftime('%H:%M:%S')
        
        if price is not None:
            symbol = "+" if change >= 0 else ""
            formatted_output = f"[{now}] PSEi: {price:,.2f} ({symbol}{change:,.2f})"
            
            # Check if price is outside the 'Safe Zone'
            if price < LOWER_LIMIT or price > UPPER_LIMIT:
                # Print in RED for alerts
                print(f"{RED}*** THRESHOLD ALERT: {formatted_output} ***{RESET}")
            else:
                # Print in GREEN for normal tracking
                print(f"{GREEN}{formatted_output}{RESET}")
        else:
            print(f"[{now}] Status: {change}")
        
        # 60-second countdown to prevent IP blocking
        for i in range(60, 0, -1):
            print(f" Next update in {i}s... ", end="\r")
            time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Monitoring stopped by user. Exiting...{RESET}")
