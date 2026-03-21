# Milestones

## Delivered

- **v1.0 Release** (2026-03-21) — Phases 1–5: transaction ledger, market/FX and portfolio math, dashboard UI, portfolio history chart, stock splits with raw/adjusted views. Archives: [.planning/milestones/v1.0-ROADMAP.md](milestones/v1.0-ROADMAP.md), [.planning/milestones/v1.0-REQUIREMENTS.md](milestones/v1.0-REQUIREMENTS.md). Tag: `v1.0`.

**Key accomplishments**

1. SQLite + SQLAlchemy ledger with Decimal; CRUD transactions; holdings from history.
2. Yahoo/`yfinance` prices and FX; cached `MarketPrice` with fallback.
3. React/Vite dashboard: summary cards, allocation donut, holdings table, transaction modal.
4. `PortfolioHistory` + batch historical fetch; Recharts time series with range and view toggles.
5. Split cache and `split_adjustment`; portfolio + history split-aware; API warnings and `view=raw|adjusted`.

- **v0.9 — Through portfolio history** (2026-03-21) — Phases 1–4 execution artifacts: [.planning/milestones/v0.9-phases/](milestones/v0.9-phases/). Snapshot roadmap: [.planning/milestones/v0.9-ROADMAP.md](milestones/v0.9-ROADMAP.md).

## In progress

- **v1.1 — Improvements** (2026-03-21) — Phases 6–8: ledger extensions, dividend automation on refresh, settings, favorites/watchlist, search API, UI/UX polish. Live planning: [.planning/REQUIREMENTS.md](REQUIREMENTS.md), [.planning/ROADMAP.md](ROADMAP.md).
