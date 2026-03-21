# Milestones

## Delivered

### v1.1 Improvements (Shipped: 2026-03-21)

**Phases completed:** 3 phases (6–8), 3 plans.

**Archives:** [.planning/milestones/v1.1-ROADMAP.md](milestones/v1.1-ROADMAP.md), [.planning/milestones/v1.1-REQUIREMENTS.md](milestones/v1.1-REQUIREMENTS.md). **Tag:** `v1.1`.

**Key accomplishments**

1. Backend ledger extensions: optional commission and tax on trades; deposit/withdrawal cash flows; `invested_capital_ils` on portfolio summary; migrations safe for SQLite.
2. Dividend automation on price refresh via `yfinance`, deduped by ticker + date; settings API for default sell tax rate; favorites and watchlist persistence with quote enrichment; `GET /api/search`.
3. Frontend flows: separate Buy/Sell and Deposit/Withdraw modals; holdings P&L / day-change toggle (session); chart month+year axis; transaction history presentation cleanup; dedicated list views.
4. Polish pass (UI-10): shared spacing/type tokens, card/table/button consistency, extended focus-visible treatment, Total P&L chroming aligned with pnl tokens.

### Known gaps (accepted at ship)

- **Formal milestone audit:** No `.planning/v1.1-MILESTONE-AUDIT.md` — optional follow-up: `/gsd:audit-milestone` for a written record.
- **UI-10 human UAT:** Implementation and automated checks are in place; human sign-off on focus/contrast and full polish checklist in `08-UAT.md` was still pending when the milestone closed.
- **Phase summaries:** Phases 6–7 have plans executed in-repo but no `*-SUMMARY.md` files; Phase 8 has `08-01-SUMMARY.md`.

---

### v1.0 Release (Shipped: 2026-03-21)

**Phases:** 1–5 — transaction ledger, market/FX and portfolio math, dashboard UI, portfolio history chart, stock splits with raw/adjusted views.

**Archives:** [.planning/milestones/v1.0-ROADMAP.md](milestones/v1.0-ROADMAP.md), [.planning/milestones/v1.0-REQUIREMENTS.md](milestones/v1.0-REQUIREMENTS.md). **Tag:** `v1.0`.

**Key accomplishments**

1. SQLite + SQLAlchemy ledger with Decimal; CRUD transactions; holdings from history.
2. Yahoo/`yfinance` prices and FX; cached `MarketPrice` with fallback.
3. React/Vite dashboard: summary cards, allocation donut, holdings table, transaction modal.
4. `PortfolioHistory` + batch historical fetch; Recharts time series with range and view toggles.
5. Split cache and `split_adjustment`; portfolio + history split-aware; API warnings and `view=raw|adjusted`.

---

### v0.9 — Through portfolio history (2026-03-21)

Phases 1–4 execution artifacts: [.planning/milestones/v0.9-phases/](milestones/v0.9-phases/). Snapshot roadmap: [.planning/milestones/v0.9-ROADMAP.md](milestones/v0.9-ROADMAP.md).

## In progress

- _None._ Start the next milestone with `/gsd:new-milestone`.
