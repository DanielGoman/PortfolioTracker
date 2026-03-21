# Phase 3 Validation: Dashboard & UI

## Phase Goal
Build the minimal web frontend to visualize the portfolio, including summary metrics, asset allocation, holdings details, and transaction management.

## Observable Truths (UAT)
- [ ] **Infrastructure**: `frontend` directory contains a Vite/React project that starts on `localhost:5173`.
- [ ] **Connectivity**: The frontend successfully fetches data from the FastAPI backend on `localhost:8000`.
- [ ] **Theme**: The application uses the "Carbon Mint" dark theme palette consistently.
- [ ] **Layout**: A fixed sidebar provides navigation between "Dashboard" and "Transactions" views.
- [ ] **Metrics**: Dashboard summary cards display accurate Total Value, P&L (absolute and percentage), and Cash Balance.
- [ ] **Allocation**: Donut chart correctly groups holdings beyond the top 10 into an "Other" segment.
- [ ] **Holdings**: Table displays all current positions with Unrealized P&L color-coded (green for profit, red for loss).
- [ ] **Audit**: Transaction list displays the full ledger history.
- [ ] **Entry**: Adding a transaction via the floating `<dialog>` modal updates the portfolio in real-time.
- [ ] **Correction**: Deleting a transaction removes it from the ledger and reflects in the dashboard.

## Technical Artifacts
- **Frontend Core**: `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`.
- **API Integration**: `frontend/src/api/client.ts` (Typed Axios client).
- **Style System**: `frontend/src/styles/variables.css` (CSS variables), `frontend/src/styles/main.css`.
- **Logic Utilities**: `frontend/src/utils/allocation.ts` (Top 10 + Other logic).
- **Layout Components**: `frontend/src/components/layout/Sidebar.tsx`, `frontend/src/components/layout/Layout.tsx`.
- **Feature Components**:
  - `frontend/src/components/dashboard/Dashboard.tsx`
  - `frontend/src/components/dashboard/AllocationDonut.tsx`
  - `frontend/src/components/dashboard/HoldingsTable.tsx`
  - `frontend/src/components/transactions/TransactionList.tsx`
  - `frontend/src/components/shared/TransactionModal.tsx`

## Critical Links
- **CORS**: Backend `main.py` MUST permit requests from `http://localhost:5173`.
- **API URL**: Frontend `.env` MUST define `VITE_API_URL=http://localhost:8000`.
- **Modal Interaction**: `TransactionModal.tsx` MUST use the native `showModal()` method on the `<dialog>` element.
- **Data Transformation**: `AllocationDonut.tsx` MUST use the `transformHoldings` utility to ensure readability.

## Automated Verification
```bash
# Frontend Tests
cd frontend && npm test

# Build Verification
cd frontend && npm run build
```

## Manual Verification Steps
1. Start Backend: `uvicorn app.main:app --reload` (in `backend` directory).
2. Start Frontend: `npm run dev` (in `frontend` directory).
3. Visit `http://localhost:5173`.
4. Verify "Dashboard" shows summary cards and donut chart.
5. Verify "Holdings" table has color-coded P&L.
6. Switch to "Transactions" view via sidebar.
7. Open "Add Transaction" modal, enter a new trade (e.g., BUY 5 MSFT @ $400 USD).
8. Verify transaction appears in list and Dashboard metrics update.
9. Delete the transaction and verify metrics revert.
