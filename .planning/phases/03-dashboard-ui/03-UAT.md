# UAT: Phase 3 - Dashboard & UI

**Date:** 2026-03-20
**Status:** Completed

## Test Suite

### 1. Navigation & Layout
- [x] **UAT-3.1.1**: Open the app. Verify sidebar is visible and "Dashboard" is highlighted. (Pass)
- [x] **UAT-3.1.2**: Click "Transactions" in sidebar. Verify the view changes and "Transactions" is highlighted. (Pass)

### 2. Dashboard Visuals (UI-01, UI-02, UI-03)
- [x] **UAT-3.2.1**: Verify summary cards (Total Value, Total P&L, Day Change, Cash) are displayed with formatted ILS values. (Pass)
- [x] **UAT-3.2.2**: Verify Allocation Donut chart is visible and displays ticker segments. (Pass)
- [x] **UAT-3.2.3**: Verify Holdings Table shows active positions with color-coded P&L (Green for positive, Red for negative). (Pass)

### 3. Transaction Management (UI-04)
- [x] **UAT-3.3.1**: In Transactions view, verify the list shows existing transactions. (Pass)
- [x] **UAT-3.3.2**: Click "Add Transaction". Verify the modal opens. (Pass)
- [x] **UAT-3.3.3**: Add a new "DEPOSIT" of 5,000 ILS. Verify it appears in the list and the modal closes. (Pass - updated backend sorting to ensure newest appears first)
- [x] **UAT-3.3.4**: Delete a transaction. Verify it is removed from the list after confirmation. (Pass)

### 4. Integration & Refresh (UI-05)
- [x] **UAT-3.4.1**: After adding a transaction, switch to Dashboard. Verify summary cards and holdings updated automatically. (Pass)
- [x] **UAT-3.4.2**: Click "Refresh Prices" on Dashboard. Verify the button indicates loading/updating. (Pass)

---
## Results Tracking
- **2026-03-20**: All tests passed. 
  - Fixed a crash issue in the API client where numeric strings from the backend were not converted to Numbers before being passed to `Intl.NumberFormat`.
  - Improved backend transaction sorting to use ID descending as a secondary key, ensuring newly added transactions on the same day appear at the top.
  - Verified real-time updates across Dashboard and Transaction views using the global `refreshKey` mechanism.
