# Phase 1 Context: Core Transaction Layer

## Phase Goal
Establish the immutable transaction ledger using FastAPI, SQLAlchemy, and SQLite, and provide the foundational endpoints for transaction management and initial portfolio state calculation.

## Decisions

### 1. Transaction Validation & Fields
- **Ticker Symbols**: All tickers will be forced to uppercase (e.g., AAPL).
- **Asset Names**: The system will attempt to auto-fetch asset names (e.g., Apple Inc.) from `yfinance` but allow user manual input as a fallback.
- **Data Precision**: Use of Python's `Decimal` and SQLAlchemy's `Numeric` types for all financial values (price, shares) is mandatory.

### 2. Multi-currency & FX
- **ILS Base Currency**: ILS is the primary reporting currency.
- **Historical FX**: For non-ILS transactions, the system will attempt to auto-fetch the historical FX rate for the transaction date.
- **Storage**: Each transaction will store both the original currency data (price, total) and the calculated ILS-equivalent value at the time of the trade.

### 3. API Design
- **GET /transactions**: Returns raw transaction data (basic DB fields) sorted with the newest transactions first (LIFO).
- **GET /portfolio**: Portfolio state (holdings, average cost, P&L) will be recalculated on-the-fly from the transaction ledger for every request to ensure consistency and simplicity.

### 4. Integrity Checks
- **Calculated State**: Holdings are derived from the event history.
- **Validation**: Basic integrity checks for ticker presence and share count will be applied during POST /transactions.

## Code Context
- **Greenfield**: No existing code to integrate with.
- **Tech Choice**: FastAPI (Backend), SQLAlchemy/SQLite (Persistence), yfinance (Market Data).

## Deferred Ideas
- **Cached State**: Caching computed positions for performance optimization is deferred to a future performance-focused phase.
- **Split Handling**: Automatic split adjustment logic is explicitly scheduled for Phase 5.
