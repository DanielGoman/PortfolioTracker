from app.services.market import MarketService
from app.database import SessionLocal
import time

def test_cache():
    db = SessionLocal()
    tickers = ["AAPL", "USDILS=X"]
    print(f"Testing update_prices_cache for: {tickers}")
    
    start = time.time()
    success = MarketService.update_prices_cache(db, tickers, force=True)
    print(f"Success: {success}")
    print(f"Total time: {time.time() - start:.4f}s")
    db.close()

if __name__ == "__main__":
    test_cache()
