# PortfolioTracker

## What this is

A local-first, personal investment portfolio tracker for stocks and ETFs. It tracks transactions, calculates current holdings (including split-adjusted views), provides P&L analysis, and visualizes allocation and historical value over time in ILS.

## Core value

Users can see their real-time portfolio value, P&L, and asset allocation in a clean, minimal dashboard that converts multi-currency holdings into a single ILS base currency.

## Current state (v1.0 shipped)

- **Version:** v1.0 Release (2026-03-21)
- **Stack:** React (Vite) + FastAPI + SQLite/SQLAlchemy; market data via `yfinance`.
- **Shipped:** Full roadmap Phases 1–5 — ledger, market/FX, dashboard UI, portfolio history chart, corporate actions (splits) with raw vs adjusted disclosure.
- **Archive:** `.planning/milestones/v1.0-ROADMAP.md`, `v1.0-REQUIREMENTS.md`; summary in `MILESTONES.md`.

## Requirements

### Validated (v1.0)

- ✓ **TRNS / HOLD / MKT / UI / HIST (through HIST-03)** — transaction CRUD, Decimal precision, live prices and FX with cache, portfolio and allocation metrics, dashboard and transaction UI, historical NAV series and chart, stock split handling with API warnings and display toggle.

### Active

- [ ] **Daily use hardening** — operational fixes and polish discovered while using the app (no formal REQ id yet).
- [ ] **Next-milestone requirements** — to be defined in a new `REQUIREMENTS.md` via `/gsd-new-milestone`.

### Out of scope

- Authentication and user accounts (personal local tool only)
- Docker/CI/CD (manual local development only)
- Real-time trade execution (tracking only)
- Advanced tax reporting/optimization

## Next milestone goals (draft)

- Capture real-world gaps (e.g. ILA/TASE quote semantics, history refresh UX) as explicit requirements.
- Optional: broker import, backups, or performance — prioritize when you run `/gsd-new-milestone`.

## Context

- Local-first app on localhost; single-user.
- Holdings state is derived from the immutable transaction ledger; split factors applied in the calculation layer only.
- No separate historical holdings table beyond `PortfolioHistory` snapshots.

## Constraints

- **Tech stack:** React, FastAPI, SQLite, SQLAlchemy, yfinance, Recharts.
- **Environment:** Localhost development only.
- **Budget:** Free APIs (yfinance).

## Key decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| SQLite | Simple, local-first database, no setup required. | ✓ Good |
| FastAPI | Fast Python backend with OpenAPI docs. | ✓ Good |
| ILS base currency | Single reporting currency for total value. | ✓ Good |
| Calculated state | Derive positions from transactions for consistency. | ✓ Good |
| Immutable ledger + split adjustment | Preserve audit trail; apply splits in valuation layer. | ✓ Good (v1.0) |

<details>
<summary>Pre–v1.0 milestone notes (collapsed)</summary>

Earlier validated scope included Phases 1–4 under development toward v1.0; Phase 5 (splits) completed the release. See archived requirements for full REQ traceability.

</details>

---
*Last updated: 2026-03-21 after v1.0 milestone completion*
