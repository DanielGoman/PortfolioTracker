# Phase 3 Context: Dashboard & UI

## Phase Goal
Build a minimal, high-impact web frontend using React (Vite) and Recharts that provides a clear overview of the portfolio's performance, current holdings, and transaction management.

## Decisions

### 1. Layout & UI Density
- **Sidebar Navigation**: The application will use a modern sidebar-based layout for primary navigation between Dashboard, Transactions, and (future) History views.
- **Spacious Design**: Prioritize readability with generous padding, large text, and "card-style" containers for summary metrics. The UI should feel modern and less like a spreadsheet.

### 2. Visual Language & Theme
- **Dark Mode Default**: A sleek, dark-themed interface inspired by professional trading and financial tools (e.g., Bloomberg/TradingView style).
- **Traditional P&L Colors**: High-contrast **Green** for gains/positive changes and **Red** for losses/negative changes.
- **Micro-interactions**: Subtle hover effects for table rows and chart segments to enhance the "live" feel of the dashboard.

### 3. User Interaction
- **Floating Modal for Transactions**: New transactions (BUY, SELL, DEPOSIT, etc.) will be added via a non-disruptive floating modal form accessible from any page.
- **Inline Actions**: Quick delete actions for transactions within the list view.

### 4. Allocation Visualization
- **Top 10 + "Other" Donut Chart**: The allocation chart will group smaller holdings (outside the top 10) into an "Other" category to maintain visual clarity.
- **Interactive Legend**: Users can hover over legend items to highlight corresponding donut segments and potentially click to filter/toggle visibility.

## Code Context
- **Framework**: React (Vite) with TypeScript.
- **Styling**: Vanilla CSS (no Tailwind/Bootstrap) to maintain total control over the minimal aesthetic.
- **Charts**: Recharts library for all data visualizations.
- **State Management**: Simple React `useState`/`useEffect` for fetching data (no complex Redux/Zustand needed for this scale).
- **Environment**: Use `VITE_API_URL` to connect to the FastAPI backend on `localhost:8000`.

## Deferred Ideas
- **Light/Dark Toggle**: A theme switcher is deferred to a future customization-focused phase (v1.1).
- **Advanced Filtering**: Filtering transactions by date range or asset type is deferred.
- **Mobile Responsiveness**: The initial focus is on the desktop experience; a mobile-optimized layout is deferred.
