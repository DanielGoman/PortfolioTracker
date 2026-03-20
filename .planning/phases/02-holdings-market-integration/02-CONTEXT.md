# Phase 2 Context: Holdings & Market Integration

## Phase Goal
Integrate live market data and multi-currency conversion for dashboard metrics (Total Value, P&L, Allocation). Add support for cash management and account balance tracking.

## Decisions

### 1. Market Data & Caching
- **Price Refresh Strategy**: Implement short-term caching (5-15 mins) to speed up repeat requests and respect yfinance API limits.
- **Data Fallback**: If yfinance fails to fetch a price for a specific ticker, fallback to the last successfully cached price in the database.
- **FX Conversion**: For portfolio-wide metrics, always use the most recent live FX rates to convert all asset values to ILS.

### 2. Portfolio Metrics & P&L
- **P&L Calculation**: Total Unrealized P&L will be calculated as `(Current Market Value in ILS) - (Total Cost Basis in ILS)`. This provides a simple, consolidated performance view.
- **Dashboard Stats**: The summary cards will display Total Value (ILS), Day Change ($/%), and Total P&L ($/%).

### 3. Cash & Balance Management
- **Cash Accounts**: Track as a single base currency account (ILS) for simplicity.
- **Cash Flow Ops**: Support DEPOSIT, WITHDRAW, DIVIDEND, and INTEREST transaction types.
- **Calculation Logic**: The account balance is ledger-based: `Sum of (Deposits + Sells + Dividends + Interest) - Sum of (Withdrawals + Buys)`.
- **Initialization**: Users can insert historical 'DEPOSIT' transactions to set an initial balance or record replenishments.

### 4. API Response
- **GET /portfolio**: Extend the response to include a summary object with the total portfolio metrics (Total Value, Total P&L, Total Day Change) alongside the position list.

## Code Context
- **Models**: Add a new `type` field to the `Transaction` model for cash operations (DEPOSIT, WITHDRAW, etc.) if not already covered.
- **Services**: Extend `market.py` to handle real-time price fetching and price caching in a new `market_prices` table.
- **Endpoints**: Update `/portfolio` to handle cash balance and summary metrics.

## Deferred Ideas
- **Detailed FX P&L Breakdown**: Separating investment gains from currency gains is deferred for now to maintain simplicity.
- **Multi-Currency Cash Accounts**: Support for separate USD, EUR, etc., cash buckets is deferred.
