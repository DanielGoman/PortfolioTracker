import httpx
import json
from decimal import Decimal
import time
from datetime import date

BASE_URL = "http://localhost:8000/api"

def run_uat():
    print("\n--- Phase 2 UAT: Holdings & Market Integration ---")
    
    # --- 1. Cash Operations ---
    print("\n[UAT-2.1.1] DEPOSIT 10,000 ILS (1_000_000 agorot)...")
    r = httpx.post(f"{BASE_URL}/transactions/", json={
        "ticker": "CASH", "type": "DEPOSIT", "shares": 1, "price": 1_000_000, "currency": "ILA", "date": str(date.today())
    })
    print(f"Status: {r.status_code}")
    
    r = httpx.get(f"{BASE_URL}/portfolio/cash")
    initial_balance = Decimal(str(r.json()["balance_ils"]))
    print(f"Initial Balance: {initial_balance} ILS")
    
    print("\n[UAT-2.1.2] WITHDRAW 2,000 ILS (200_000 agorot)...")
    httpx.post(f"{BASE_URL}/transactions/", json={
        "ticker": "CASH", "type": "WITHDRAW", "shares": 1, "price": 200_000, "currency": "ILA", "date": str(date.today())
    })
    r = httpx.get(f"{BASE_URL}/portfolio/cash")
    after_withdraw = Decimal(str(r.json()["balance_ils"]))
    print(f"Balance after WITHDRAW: {after_withdraw} ILS")
    if after_withdraw == initial_balance - 2000:
        print("SUCCESS: WITHDRAW correct.")
    else:
        print("FAILED: WITHDRAW incorrect.")

    print("\n[UAT-2.1.3] DIVIDEND 150 ILS (15_000 agorot) for 'AAPL'...")
    r = httpx.post(f"{BASE_URL}/transactions/", json={
        "ticker": "AAPL", "type": "DIVIDEND", "shares": 0, "price": 15_000, "currency": "ILA", "date": str(date.today())
    })
    print(f"Status: {r.status_code}")
    print(f"ils_value returned: {r.json()['ils_value']}")
    r = httpx.get(f"{BASE_URL}/portfolio/cash")
    after_dividend = Decimal(str(r.json()["balance_ils"]))
    print(f"Balance after DIVIDEND: {after_dividend} ILS")
    if after_dividend == after_withdraw + 150:
        print("SUCCESS: DIVIDEND correct.")
    else:
        print("FAILED: DIVIDEND incorrect.")

    # --- 2. Market Data & Caching ---
    # Need some actual holdings for this
    print("\nAdding 'AAPL' holding (10 shares at $150)...")
    httpx.post(f"{BASE_URL}/transactions/", json={
        "ticker": "AAPL", "type": "BUY", "shares": 10, "price": 150, "currency": "USD", "date": str(date.today())
    })

    print("\n[UAT-2.2.1] Fetching with REFRESH=TRUE...")
    start = time.time()
    r = httpx.get(f"{BASE_URL}/portfolio/?refresh=true", timeout=60.0)
    print(f"Refresh Fetch took: {time.time() - start:.4f}s")
    if r.status_code == 200:
        print("SUCCESS: Data fetched from yfinance.")
    else:
        print(f"FAILED: Status {r.status_code}")

    print("\n[UAT-2.2.2] Fetching from CACHE (refresh=false)...")
    start = time.time()
    r = httpx.get(f"{BASE_URL}/portfolio/")
    elapsed = time.time() - start
    print(f"Cached Fetch took: {elapsed:.4f}s")
    if elapsed < 0.2:
        print("SUCCESS: Cache hit confirmed.")
    else:
        print("FAILED: Too slow for cache.")

    print("\n[UAT-2.2.3] Verifying AAPL conversion...")
    data = r.json()
    aapl = next((p for p in data["positions"] if p["ticker"] == "AAPL"), None)
    if aapl:
        print(f"AAPL current_price (ILS): {aapl['current_price']}")
        print(f"AAPL unrealized_pnl (ILS): {aapl['unrealized_pnl']}")
        if Decimal(str(aapl["current_price"])) > 0:
             print("SUCCESS: Conversion active.")
        else:
             print("FAILED: Price is 0.")
    else:
        print("FAILED: AAPL not found in positions.")

    # --- 3. Portfolio Summary & P&L ---
    # UAT-2.3.1 (BUY 10 AAPL) - Already done above
    print("\n[UAT-2.3.1] unrealized_pnl_ils check...")
    summary = data["summary"]
    print(f"Unrealized P&L ILS: {summary['unrealized_pnl_ils']}")
    if Decimal(str(summary['unrealized_pnl_ils'])) != 0:
        print("SUCCESS: P&L visible.")
    else:
        print("FAILED: P&L is 0.")

    print("\n[UAT-2.3.2] SELL 5 AAPL at $170...")
    httpx.post(f"{BASE_URL}/transactions/", json={
        "ticker": "AAPL", "type": "SELL", "shares": 5, "price": 170, "currency": "USD", "date": str(date.today())
    })
    r = httpx.get(f"{BASE_URL}/portfolio/")
    summary = r.json()["summary"]
    print(f"Realized P&L ILS: {summary['realized_pnl_ils']}")
    if Decimal(str(summary['realized_pnl_ils'])) != 0:
        print("SUCCESS: Realized P&L calculated.")
    else:
        print("FAILED: Realized P&L is 0.")

    print("\n[UAT-2.3.3] Day Change check...")
    print(f"Day Change ILS: {summary['day_change_ils']}")
    print(f"Day Change %: {summary['day_change_pct']}")
    if Decimal(str(summary['day_change_pct'])) != 0:
        print("SUCCESS: Day Change active.")
    else:
        print("WARNING: Day Change is 0 (maybe after hours or same as yesterday close).")

if __name__ == "__main__":
    run_uat()
