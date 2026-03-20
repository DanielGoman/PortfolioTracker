import yfinance as yf
import time

def test_yf():
    tickers = ["AAPL", "USDILS=X"]
    print(f"Testing yfinance for: {tickers}")
    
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

if __name__ == "__main__":
    test_yf()
