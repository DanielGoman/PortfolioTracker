# Phase 4 Validation: Portfolio History

This document outlines the validation criteria and tests for verifying the implementation of historical portfolio tracking and visualization.

## 1. Backend: Data Accuracy & Persistence

### 1.1 Model Verification
- [ ] `PortfolioHistory` table exists in SQLite with `date` (PK) and `total_value_ils`.
- [ ] Values are stored with `Decimal` precision.

### 1.2 Backfill Logic (HistoryService)
- [ ] Backfill correctly identifies the first transaction date.
- [ ] Daily values align with manual spot checks (e.g., Value at date X = (Holdings at X * Prices at X) + Cash at X).
- [ ] Weekends and holidays are handled via forward-fill (`ffill`) of prices.
- [ ] No duplicate entries for the same date after multiple reruns.

### 1.3 API Performance
- [ ] `/api/portfolio/history` returns in < 200ms for all ranges.
- [ ] Range filtering (`1M`, `3M`, `1Y`, `ALL`) correctly subsets the database results.

## 2. Frontend: Visualization & UX

### 2.1 Chart Rendering (AreaChart)
- [ ] Chart displays a continuous line/area for the selected range.
- [ ] "Carbon Mint" gradient fill is applied correctly.
- [ ] Tooltip shows human-readable date and formatted ILS value.

### 2.2 Performance Toggles
- [ ] Toggling to "% Growth" correctly calculates relative performance from the first point in the series.
- [ ] Range buttons (`1M`, `3M`, `1Y`, `ALL`) trigger a new fetch and update the chart.

### 2.3 Visual Smoothness (Aggregation)
- [ ] `1Y` and `ALL` ranges show aggregated weekly points rather than crowded daily points.
- [ ] Transition between ranges is smooth without component "flicker".

## 3. Integration & Sync
- [ ] Adding/Deleting a transaction triggers a background "catch-up" backfill or invalidates the current history cache.
- [ ] Dashboard shows both current summary cards and the historical chart in a cohesive layout.

## Final Sign-off
- [ ] All `npm test` and `pytest` runs pass.
- [ ] Production build (`npm run build`) is successful.
