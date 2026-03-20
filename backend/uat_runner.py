import httpx
import json
from decimal import Decimal
import time

BASE_URL = "http://localhost:8000/api"

def run_tests():
    print("\n--- Running Updated UAT: Market Data and Caching ---")
    
    # 1. Fetch with Refresh (should be slow ~2s)
    print("\n[UAT-2.2.1] Fetching with REFRESH=TRUE...")
    start_time = time.time()
    try:
        r = httpx.get(f"{BASE_URL}/portfolio/?refresh=true", timeout=30.0)
        elapsed = time.time() - start_time
        print(f"Refresh Fetch took: {elapsed:.4f}s")
    except httpx.ReadTimeout:
        print("FAILED: Request timed out after 30s. yfinance might be slow.")
        return
    
    # 2. Fetch WITHOUT Refresh (should be fast < 0.1s)
    print("\n[UAT-2.2.2] Fetching from CACHE (refresh=false)...")
    start_time = time.time()
    r = httpx.get(f"{BASE_URL}/portfolio/")
    elapsed = time.time() - start_time
    print(f"Cached Fetch took: {elapsed:.4f}s")
    
    if elapsed < 0.1:
        print("SUCCESS: Cache hit confirmed.")
    else:
        print(f"FAILED: Cache hit too slow ({elapsed:.4f}s). Check database performance or implementation.")

    # 3. Verify Summary and P&L
    data = r.json()
    print("\nPortfolio Summary:")
    print(json.dumps(data["summary"], indent=2))
    
    # 4. Verify AAPL Position conversion
    aapl = next((p for p in data["positions"] if p["ticker"] == "AAPL"), None)
    if aapl:
        print("\nAAPL Position (Converted to ILS):")
        print(json.dumps(aapl, indent=2))
        
        # Verify ILS price is roughly USD price * 3.6 (current rate)
        # Assuming AAPL ~$170 -> ILS ~612
        if Decimal(str(aapl["current_price"])) > 500:
            print("SUCCESS: FX conversion looks active.")
        else:
            print(f"WARNING: Unexpected ILS price: {aapl['current_price']}. Check FX rates.")

if __name__ == "__main__":
    run_tests()
