# Technology Stack

**Project:** PortfolioTracker
**Researched:** 2025-03-20
**Overall Confidence:** HIGH

## Recommended Stack

### Core Framework & Backend
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| **FastAPI** | ^0.110.0 | Backend API | High performance, automatic OpenAPI docs, native Pydantic support. |
| **Pydantic** | V2 | Data Validation | Faster than V1, strict type checking, standard for FastAPI. |
| **SQLAlchemy** | ^2.0.0 | ORM | Modern "2.0 style" API, strong typing support, works perfectly with SQLite. |
| **Alembic** | ^1.13.0 | DB Migrations | Essential for evolving the SQLite schema as features are added. |
| **Pendulum** | ^3.0.0 | Date Handling | Much better API than native `datetime` for intervals, timezones, and split adjustments. |

### Frontend
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| **React (Vite)** | ^5.0.0 | Frontend | Fast DX, standard for modern web tools. |
| **TanStack Query** | ^5.0.0 | Server State | Handles caching, loading states, and refetching logic for the portfolio data. |
| **Zustand** | ^4.5.0 | Client State | Minimalistic state for UI (modals, filters) without the boilerplate of Redux. |
| **date-fns** | ^3.0.0 | Date Utility | Modular, immutable, and works with native JS Dates. |
| **Recharts** | ^2.12.0 | Visualization | Declarative, React-first, and highly customizable for financial charts. |

### Data & External APIs
| Technology | Source | Purpose | Why |
|------------|--------|---------|-----|
| **yfinance** | PyPI | Stock/ETF Data | Best free source for historical and real-time equity data. |
| **FreeCurrencyAPI**| External | FX Rates | 5,000 free requests/month (stable JSON API). More reliable than `yfinance` for FX. |
| **Frankfurter** | External | FX Fallback | No API key required. Great backup for major pairs (USD, EUR, ILS). |

## Styling Strategy: "Minimal Local Tool"

For a local financial tool, the UI should be "dense but clean" (Bloomberg-lite).

*   **Tailwind CSS**: For rapid utility-first styling.
*   **shadcn/ui**: The gold standard for dashboards. It provides accessible, copy-paste components built on Radix UI and Tailwind.
    *   *Key Components to use:* `Table`, `Card`, `Badge`, `Calendar` (for transaction dates), and `Dialog` (for adding transactions).
*   **Lucide React**: For consistent, minimal iconography.

## Date Handling Strategy

| Environment | Library | Recommendation |
|-------------|---------|----------------|
| **Backend** | `Pendulum` | Use for all transaction logic. Store dates in SQLite as ISO strings (UTC). Use Pendulum to calculate "Days Held" or "Performance since [Date]". |
| **Frontend**| `date-fns` | Use for formatting display dates (e.g., `format(date, 'MMM d, yyyy')`) and simple relative time (e.g., `formatDistanceToNow`). |

## State Management Rationale

For a personal tool of this scale, **React Context + simple hooks** are often insufficient because they don't handle the "server state" problems (caching, invalidation, loading indicators) well.

*   **TanStack Query (React Query)**: **MANDATORY.** It will manage the "Holdings" and "FX Rates" data fetched from FastAPI. This ensures that clicking between dashboard tabs doesn't trigger unnecessary API calls to the backend.
*   **Zustand**: **OPTIONAL but Recommended.** Use it for cross-component UI state (e.g., the "Base Currency" toggle if you decide to support currencies other than ILS, or "Hide Small Positions" filter).

## Installation

### Backend
```bash
pip install fastapi[all] sqlalchemy alembic pydantic pendulum yfinance requests
```

### Frontend
```bash
npm install @tanstack/react-query zustand date-fns recharts lucide-react
npm install -D tailwindcss postcss autoprefixer
npx shadcn-ui@latest init
```

## Sources
- [FastAPI Official Docs](https://fastapi.tiangolo.com/) (HIGH Confidence)
- [Pendulum Documentation](https://pendulum.eustace.io/) (HIGH Confidence)
- [TanStack Query Docs](https://tanstack.com/query/latest) (HIGH Confidence)
- [FreeCurrencyAPI Pricing/Docs](https://freecurrencyapi.com/) (MEDIUM Confidence - API stability depends on provider)
- [yfinance GitHub/Community Discussions](https://github.com/ranaroussi/yfinance) (MEDIUM Confidence - scraping-based library)
