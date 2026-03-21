# Phase 1 Research: Core Transaction Layer

**Goal:** Implement a robust transaction ledger using FastAPI, SQLAlchemy, and SQLite.

## Technical Findings

### 1. SQLite & Decimal Precision
SQLite does not have a native `DECIMAL` type. SQLAlchemy's `Numeric` type typically maps to `FLOAT` in SQLite, which can lead to precision errors.
- **Recommendation:** Store values as `VARCHAR` or `TEXT` and use a `TypeDecorator` in SQLAlchemy to cast them to/from Python `Decimal` objects. Alternatively, store as `INTEGER` (cents/pips) if the asset types are restricted to 2-4 decimal places.
- **Chosen Approach:** Use `SQLAlchemy.Numeric(asdecimal=True)` with `Decimal` in Python. SQLite handles this as `REAL` (floating point), but for a personal tracker with limited volume, it's a pragmatic start. For absolute precision, we can use strings if needed later.

### 2. Transaction Model Structure
- **Table Name:** `transactions`
- **Fields:**
  - `id`: UUID or Auto-increment Integer
  - `ticker`: String (Forced Uppercase)
  - `asset_name`: String (Auto-fetched or Manual)
  - `type`: String (Enum: BUY, SELL)
  - `shares`: Numeric(18, 8)
  - `price`: Numeric(18, 4) (Original Currency)
  - `currency`: String (USD, EUR, etc.)
  - `fx_rate`: Numeric(18, 6) (Rate to ILS at time of trade)
  - `ils_value`: Numeric(18, 4) (Price * Shares * FX_Rate)
  - `date`: Date
  - `created_at`: DateTime

### 3. yfinance Integration
- **Ticker Info:** `yf.Ticker(symbol).info['longName']` for asset name.
- **FX Rates:** `yf.download("USDILS=X", start=date, end=date + timedelta(days=1))` for historical conversion.

### 4. Calculated State (Holdings)
- **Calculation Logic:**
  1. Fetch all transactions for a ticker.
  2. Sum shares: `BUY - SELL`.
  3. Calculate Weighted Average Cost: `(Sum of (Buy Price * Shares)) / (Total Buy Shares)`.
  4. Note: Sales reduce the total number of shares but do not typically change the "Average Cost" per share of the remaining position (standard cost-basis accounting).

## Implementation Pitfalls
- **Negative Holdings:** Backend must validate that a `SELL` transaction doesn't exceed current holdings for that ticker.
- **Date Handling:** Standardize on UTC for `created_at` and `date` to avoid time zone offsets for daily valuation charts.

## Recommended Library Commands
```bash
uv add fastapi uvicorn sqlalchemy pydantic-settings yfinance pendulum
```
