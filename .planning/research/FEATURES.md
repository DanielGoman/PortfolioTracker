# Feature Landscape

**Domain:** Personal Investment Portfolio Tracker
**Researched:** 2026-03-20

## Table Stakes

Features users expect. Missing = product feels incomplete.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Transaction Log | Core source of truth for all holdings. | Low | Need fields for date, ticker, quantity, price, currency, and fees. |
| Portfolio Value Calculation | Total current value in base currency (ILS). | Med | Requires fetching current prices and FX rates. |
| P&L Analysis | Showing total gain/loss and percentage. | Med | Must account for cost basis and currency fluctuations. |
| Asset Allocation | Breakdown by ticker/category. | Low | Simple visualization of current holdings. |
| Multi-Currency | Ability to track assets in USD, EUR, ILS. | Med | Critical for modern investors; requires historical/current FX fetching. |

## Differentiators

Features that set product apart. Not expected, but valued.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Automatic Split Adjustment | User doesn't have to manually adjust transactions when a split happens. | Med | Computed dynamically during holdings calculation. |
| Point-in-Time History | Seeing what the portfolio was worth on any given day. | High | Requires calculating holdings + historical prices + historical FX for each day. |
| Dividend Reinvestment Tracking | Clearer picture of total returns. | Med | Separate transaction type; affects cost basis. |
| Local-First Privacy | Data never leaves the machine; total control. | Low | Architecture choice. |

## Anti-Features

Features to explicitly NOT build.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Real-time Trading | Too complex; security risks; not the focus. | Just track transactions after the fact. |
| Multi-user Accounts | Unnecessary for a personal local tool. | Use local filesystem for data storage. |
| Tax Optimization Advice | High legal risk; too many jurisdictions. | Provide raw P&L data and let users export it. |

## Feature Dependencies

```
Transaction Log → Current Holdings → Portfolio Value → Asset Allocation
Current Holdings + Split Log → Adjusted Holdings
Current Holdings + yfinance Market Data → Total Portfolio Value
Total Portfolio Value (over time) → Historical Performance Chart
```

## MVP Recommendation

Prioritize:
1. **Transaction CRUD**: Record buy/sell events.
2. **Current Holdings Calculator**: Sum quantities by ticker, converted to ILS using *current* rates.
3. **P&L Dashboard**: Simple view of total invested vs. total current value.
4. **Basic Asset Allocation**: Pie chart by ticker.

Defer:
- **Historical Charts**: Computationally heavy; best for Phase 2.
- **Split Adjustment**: Can be added as a logic layer later.

## Sources
- [Competitor analysis: Delta, Yahoo Finance, Ghostfolio]
- [User needs: Local-first and minimal UI]
