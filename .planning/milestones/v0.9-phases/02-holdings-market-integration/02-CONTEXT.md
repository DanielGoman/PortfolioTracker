# Phase 2 Context: Holdings & Market Integration

## Phase Goal
Integrate live market data and multi-currency conversion for dashboard metrics (Total Value, P&L, Allocation). Add support for cash management and account balance tracking.

## Decisions

### 1. Market Data & Caching
- **Price Refresh Strategy**: Prices are updated only when a user logs in or manually requests an update.
- **Rate Limiting**: Manual refresh requests are limited to once every 15 seconds.
- **Stale Data Strategy**: If a price fetch fails or data is old, show an **Explicit "Stale" Warning** (badge/icon) next to the price.
- **Data Fallback**: Fallback to the last successfully cached price in the database.
- **FX Conversion**: For portfolio-wide metrics, always use the most recent live FX rates to convert all asset values to ILS.

### 2. Portfolio Metrics & P&L
- **Day Change Baseline**: Calculated against **Yesterday's Closing Price**.
- **Day Change (Foreign Assets)**: Reflects **Stock + FX Change (Total)** — both the price movement of the asset and the exchange rate fluctuation (e.g., USD/ILS).
- **P&L Calculation**: Separate **Realized P&L** (closed trades) from **Unrealized P&L** (current paper profit).
- **Dashboard Stats**: The summary cards will display Total Value (ILS), Day Change (ILS/%), Total P&L (ILS/%), and specific Realized/Unrealized breakdowns.

### 3. Cash & Balance Management
- **Cash Accounts**: Track as a **Single ILS Account (Simple)**. All sales of foreign assets are converted to ILS at the time of the trade and stored in this unified bucket.
- **Cash Flow Ops**: Support DEPOSIT, WITHDRAW, DIVIDEND, and INTEREST transaction types.
- **Calculation Logic**: The account balance is ledger-based: `Sum of (Deposits + Sells + Dividends + Interest) - Sum of (Withdrawals + Buys)`.

### 4. API Response
- **GET /portfolio**: Extend the response to include a summary object with the total portfolio metrics (Total Value, Unrealized P&L, Realized P&L, Total Day Change) alongside the position list.

## Code Context
- **Models**: Add a new `type` field to the `Transaction` model (or ensure it supports DEPOSIT, WITHDRAW, etc.).
- **Services**: Extend `market.py` to handle real-time price fetching and price caching in a new `market_prices` table.
- **Endpoints**: Update `/portfolio` to handle cash balance and summary metrics.

## Deferred Ideas
- **Detailed FX P&L Breakdown**: Separating investment gains from currency gains is deferred.
- **Multi-Currency Cash Accounts**: Support for separate USD, EUR, etc., cash buckets is deferred.
