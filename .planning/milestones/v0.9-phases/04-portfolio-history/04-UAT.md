# UAT: Phase 4 - Portfolio History

**Date:** 2026-03-20
**Status:** In Progress

## Test Suite

### 1. Performance Visualization
- [ ] **UAT-4.1.1**: Open the Dashboard. Verify the "Portfolio Performance" AreaChart is visible between summary cards and holdings.
- [ ] **UAT-4.1.2**: Hover over the chart. Verify a tooltip appears showing the date and total value.

### 2. Time Range Selection
- [ ] **UAT-4.2.1**: Click the "1M" range. Verify chart updates to show the last 30 days.
- [ ] **UAT-4.2.2**: Click the "1Y" range. Verify chart updates and displays weekly aggregated points (visual check: points are spaced further apart).
- [ ] **UAT-4.2.3**: Click the "ALL" range. Verify it shows data since your first transaction.

### 3. Display Mode Toggles
- [ ] **UAT-4.3.1**: Verify default view is Absolute Value (ILS).
- [ ] **UAT-4.3.2**: Toggle to "% Growth". Verify the Y-axis changes to percentage and the chart start point begins at 0%.

### 4. Automatic Data Sync
- [ ] **UAT-4.4.1**: Go to Transactions and add a large DEPOSIT (e.g., 100,000 ILS).
- [ ] **UAT-4.4.2**: Return to Dashboard. Verify the chart shows a sharp jump on today's date reflecting the new cash.

---
## Results Tracking
(Tests will be updated as they are executed)
