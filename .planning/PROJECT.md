# PortfolioTracker

## What this is

A local-first, personal investment portfolio tracker for stocks and ETFs. It tracks transactions, calculates current holdings (including split-adjusted views), provides P&L analysis, and visualizes allocation and historical value over time in ILS. v1.1 adds realistic cash flows, fee/tax fields, dividend automation on refresh, curated lists, and a more polished UI on top of the v1.0 ledger.

## Core value

Users can see their real-time portfolio value, P&L, and asset allocation in a clean, minimal dashboard that converts multi-currency holdings into a single ILS base currency.

## Current milestone

**Shipped:** **v1.1 Improvements** (2026-03-21) — Phases 6–8. Archives: [.planning/milestones/v1.1-ROADMAP.md](milestones/v1.1-ROADMAP.md), [.planning/milestones/v1.1-REQUIREMENTS.md](milestones/v1.1-REQUIREMENTS.md). Tag: `v1.1`.

**Next:** Planning only — use `/gsd:new-milestone` to define v1.2+ goals, requirements, and roadmap.

## Current state

- **Baseline:** **v1.0** (2026-03-21) — Phases 1–5; [.planning/milestones/v1.0-*.md](milestones/).
- **Latest ship:** **v1.1** — ledger extensions, dividend-on-refresh, settings, favorites/watchlist, search API, split trade vs cash UX, UI polish (see archived requirements).
- **Stack:** React (Vite) + FastAPI + SQLite/SQLAlchemy; market data via `yfinance`.

## Requirements

### Validated

- ✓ **TRNS / HOLD / MKT / UI / HIST (through HIST-03)** — v1.0
- ✓ **Splits (Phase 5)** — v1.0
- ✓ **v1.1 scope** — TRNS-06/07, MKT-05, HOLD-06, SET-01, LIST-01–02, API-01, UI-06–11 (UI-10 implemented; optional human UAT sign-off noted in [.planning/MILESTONES.md](MILESTONES.md))

### Active

- _None._ Next milestone requirements will replace this section after `/gsd:new-milestone`.

### Deferred (idea backlog)

- **IMP-F01**: Broker CSV / statement import.
- **IMP-F02**: Backup/export of SQLite DB from UI.
- **IMP-F03**: Multi-currency display toggle for holdings (native + ILS).

### Out of scope

- Authentication and user accounts (personal local tool only)
- Docker/CI/CD (manual local development only)
- Real-time trade execution (tracking only)
- Advanced tax reporting/optimization (beyond optional per-trade tax + default rate)

## Context

- Local-first app on localhost; single-user.
- Holdings state is derived from the immutable transaction ledger; split factors applied in the calculation layer only.
- No separate historical holdings table beyond `PortfolioHistory` snapshots.
- Dividend rows use ex-dividend date from `yfinance`; list quotes may be stale until refresh (by design).

## Constraints

- **Tech stack:** React, FastAPI, SQLite, SQLAlchemy, yfinance, Recharts.
- **Environment:** Localhost development only.
- **Budget:** Free APIs (yfinance).

## Key decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| SQLite | Simple, local-first database, no setup required. | ✓ Good |
| FastAPI | Fast Python with OpenAPI docs. | ✓ Good |
| ILS base currency | Single reporting currency for total value. | ✓ Good |
| Calculated state | Derive positions from transactions for consistency. | ✓ Good |
| Immutable ledger + split adjustment | Preserve audit trail; apply splits in valuation layer. | ✓ Good (v1.0) |
| Dividends on refresh + dedupe | Operational realism without manual dividend entry. | ✓ Good (v1.1) |
| Design tokens for UI-10 | Shared `--space-*` / `--font-size-*` rhythm in CSS variables. | ✓ Good (v1.1) |

## Evolution

This document evolves at phase transitions and milestone boundaries.

<details>
<summary>Pre–v1.1 milestone notes (collapsed)</summary>

**v1.1 Improvements (now shipped):** Brownfield extensions only — commission/tax, deposits/withdrawals, invested capital, dividend sync, settings, lists, `/api/search`, modal split, holdings toggle, chart axis, transaction list cleanup, UI polish. Planning lived in REQUIREMENTS.md / ROADMAP.md before the v1.1 archive.

</details>

<details>
<summary>Pre–v1.0 milestone notes (collapsed)</summary>

Earlier validated scope included Phases 1–4 under development toward v1.0; Phase 5 (splits) completed the release. See archived requirements for full REQ traceability.

</details>

---
*Last updated: 2026-03-21 after v1.1 milestone*
