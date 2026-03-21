# Phase 4 Plan 01: Portfolio History Foundation Summary

Initialize the data models and market service extensions for historical tracking.

## Completed Tasks

### Task 1: PortfolioHistory Model and Schema
- Added `PortfolioHistory` model to `backend/app/models.py` with `date` (PK) and `total_value_ils`.
- Added `PortfolioHistoryPoint` and `PortfolioHistoryResponse` schemas to `backend/app/schemas.py`.
- Created `backend/app/tests/test_history_models.py` to verify the model functionality.
- **Commit:** `39cbf18`

### Task 2: Batch Historical Market Data and FX
- Implemented `get_historical_prices_batch(tickers, start_date, end_date)` in `MarketService`.
- Implemented `get_historical_fx_batch(currencies, start_date, end_date)` in `MarketService`.
- Updated `backend/test_yf_direct.py` to include tests for batch fetching.
- **Commit:** `fc96c88`

## Key Decisions
- **`PortfolioHistory` Primary Key:** Used `date` as the primary key for the history table, as we only store one valuation per day.
- **Batch Fetching:** Used `yf.download` with `group_by='ticker'` for efficient batch fetching of historical prices and FX rates. This reduces the number of network requests significantly when reconstructing portfolio history.
- **Handling Single vs. Multiple Tickers:** Implemented logic in `get_historical_prices_batch` to handle both cases since `yfinance` returns different column structures for single vs. multiple tickers.

## Tech-Stack Updates
- `yfinance` used for historical batch downloads.
- `pandas` used for processing time-series data from `yfinance`.

## Key Files
- `backend/app/models.py`: Added `PortfolioHistory` model.
- `backend/app/schemas.py`: Added history-related schemas.
- `backend/app/services/market.py`: Added batch fetching methods.
- `backend/app/tests/test_history_models.py`: New unit tests for the history model.
- `backend/test_yf_direct.py`: Updated tests for batch fetching.

## Self-Check: PASSED
- [x] All tasks executed.
- [x] Each task committed individually.
- [x] No deviations from plan.
- [x] All success criteria met.
