# Phase 4 Context: Portfolio History

## Phase Goal
Implement persistent time-series tracking of portfolio value to enable historical performance visualization via an interactive area chart.

## Decisions

### 1. Historical Data Strategy
- **Persistent Snapshots**: The system will calculate and store daily portfolio snapshots in a new `portfolio_history` table. This ensures the chart loads instantly without re-calculating history from `yfinance` on every request.
- **Full Backfill**: Upon initialization of this phase, a one-time "backfill" task will run to calculate daily historical values from the date of the very first transaction in the ledger up to today.

### 2. Granularity & Range
- **Weekly Aggregation**: While data will be stored daily for precision, the frontend chart will aggregate long ranges (e.g., 1 Year or All-Time) into weekly points to improve rendering performance and visual "smoothness."
- **Standard Presets**: The UI will provide fixed range buttons: **1 Month (1M)**, **3 Months (3M)**, **1 Year (1Y)**, and **All-Time (ALL)**.

### 3. Performance Metrics
- **Dual View Toggle**: The chart will support a toggle to switch between **Absolute Value (ILS)** and **Relative Growth (%)** from the start of the selected period.
- **Total Value Focus**: The chart will display only the total portfolio value. A secondary "Net Invested" line is explicitly out of scope for this phase to maintain a minimal aesthetic.

### 4. Visuals & Interaction
- **Area Chart (Gradient)**: The visualization will use a Recharts `AreaChart` with a subtle gradient fill underneath the line, consistent with the "Carbon Mint" dark theme.
- **Simple Tooltip**: The hover tooltip will remain minimal, showing only the **Date** and the **Total Value** (or % growth) for that specific point.

## Code Context
- **Database**: Add a `portfolio_history` table with fields: `date` (primary key), `total_value_ils`, and potentially a JSON blob for `metadata` (if needed for debugging).
- **Services**: Extend `market.py` to include a `get_historical_prices_batch` function to fetch multiple tickers' historical data efficiently for the backfill.
- **Task**: Implement a `HistoryService` to handle the backfill logic and nightly snapshot updates.
- **Endpoints**: Add `GET /portfolio/history?range=...` to return aggregated time-series data.

## Deferred Ideas
- **Individual Asset History**: Tracking the performance of specific stocks over time is deferred.
- **Benchmark Comparison**: Comparing portfolio growth against the S&P 500 or other indices is deferred.
- **Net Invested tracking**: Visualizing the gap between value and cost basis over time is deferred.
