# Domain Pitfalls

**Domain:** Personal Investment Portfolio Tracker
**Researched:** 2026-03-20

## Critical Pitfalls

### Pitfall 1: Float Precision Errors
**What goes wrong**: Using `float` for currency or share quantities leads to tiny rounding errors (e.g., $10.0000000001) that accumulate and break reconciliation.
**Prevention**: Use the `Decimal` type in Python and `decimal`/`numeric` equivalent in SQL for all financial and quantity values.

### Pitfall 2: Confusing Nominal vs. Adjusted History
**What goes wrong**: Entering a transaction from 2018 with today's "split-adjusted" price, OR fetching historical prices that are already adjusted without knowing it.
**Prevention**: Decide on a "Source of Truth" (e.g., Transactions are always NOMINAL). Ensure `yfinance` settings (`auto_adjust=False`) match the calculation engine's expectations.

## Moderate Pitfalls

### Pitfall 1: Incorrect FX Reference for Gains
**What goes wrong**: Calculating P&L using the current FX rate for the original cost basis. This hides currency gain/loss and makes the "market gain" misleading.
**Prevention**: Record the FX rate at the time of the transaction. Track both "Local Gain" and "Currency Gain" separately to give the user a complete picture.

### Pitfall 2: Handling Cash Balances
**What goes wrong**: Tracking only assets (stocks) but not the cash in the brokerage account.
**Prevention**: Treat "Cash" as just another ticker/asset in the transaction log, or ensure the "Total Invested" calculation accounts for uninvested cash.

## Minor Pitfalls

### Pitfall 1: Ticker Symbol Changes
**What goes wrong**: A stock changes its ticker (e.g., FB -> META).
**Prevention**: Allow users to link old and new tickers in a metadata table, or use ISIN/FIGI codes for identification (though tickers are easier for local-first yfinance lookups).

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| Multi-Currency | FX rates missing for specific dates. | Implement a "nearest-neighbor" or "last-known-value" fallback for FX rates. |
| Split Logic | Fractional shares after a split. | Ensure rounding logic matches the brokerage (usually 4-8 decimal places). |
| Historical Charts | Rate limiting on `yfinance`. | Implement batch fetching and aggressive SQLite caching for historical data. |

## Sources
- [Post-mortems from Ghostfolio and GnuCash contributors]
- [StackOverflow discussions on "yfinance auto_adjust"]
