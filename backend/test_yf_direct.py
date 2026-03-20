import yfinance as yf
import time
from datetime import date, timedelta
import pandas as pd
from app.services.market import MarketService

def test_yf_live():
    tickers = ["AAPL", "USDILS=X"]
    print(f"Testing live yfinance for: {tickers}")
    
    start = time.time()
    try:
        data = yf.Tickers(" ".join(tickers))
        for t_name in tickers:
            t = data.tickers[t_name]
            print(f"\nTicker: {t_name}")
            # Try fast_info
            try:
                print(f"  Fast Price: {t.fast_info['last_price']}")
            except Exception as e:
                print(f"  Fast Info Failed: {e}")
            
            # Try info
            try:
                print(f"  Regular Price: {t.info.get('regularMarketPrice')}")
            except Exception as e:
                print(f"  Regular Info Failed: {e}")
                
    except Exception as e:
        print(f"Batch Failed: {e}")
    
    print(f"\nTotal time: {time.time() - start:.4f}s")

def test_historical_batch():
    tickers = ["AAPL", "MSFT", "USDILS=X"]
    start_date = date(2023, 12, 1)
    end_date = date(2023, 12, 5)
    print(f"\nTesting historical batch (MarketService) for: {tickers} from {start_date} to {end_date}")
    
    start = time.time()
    results = MarketService.get_historical_prices_batch(tickers, start_date, end_date)
    duration = time.time() - start
    
    if not results:
        print("No results returned.")
        return

    for d_date in sorted(results.keys()):
        print(f"Date: {d_date}")
        for ticker, price in results[d_date].items():
            print(f"  {ticker}: {price}")
    
    print(f"Batch fetch took {duration:.4f}s")

def test_fx_batch():
    currencies = ["USD", "EUR", "ILS"]
    start_date = date(2023, 12, 1)
    end_date = date(2023, 12, 5)
    print(f"\nTesting FX batch (MarketService) for: {currencies} from {start_date} to {end_date}")
    
    results = MarketService.get_historical_fx_batch(currencies, start_date, end_date)
    
    for d_date in sorted(results.keys()):
        print(f"Date: {d_date}")
        for curr, rate in results[d_date].items():
            print(f"  {curr}: {rate}")

if __name__ == "__main__":
    test_yf_live()
    test_historical_batch()
    test_fx_batch()
