# PortfolioTracker

## What this is

A local-first, personal investment portfolio tracker for stocks and ETFs. It tracks transactions, calculates current holdings (including split-adjusted views), provides P&L analysis, and visualizes allocation and historical value over time in ILS.

## Core value

Users can see their real-time portfolio value, P&L, and asset allocation in a clean, minimal dashboard that converts multi-currency holdings into a single ILS base currency.

## Current Milestone: v1.1 Improvements

**Goal:** Harden daily use with realistic cash flows, fees and tax hints, automatic dividends on refresh, curated lists, and a more polished, intentional UI — without breaking the v1.0 ledger and valuation model.

**Target features:**

- Optional **commission** and **tax** on trades; **deposit/withdraw** cash movements; **invested capital** on the summary.
- **Dividend** rows created automatically when refreshing prices (yfinance), with deduplication.
- **Settings** (default sell tax rate); **Favorites** and **Watchlist** (persisted + dedicated views).
- **GET /api/search** for the transaction UI; split **Buy/Sell** vs **Deposit/Withdraw** flows; session **P&L / day-change %** toggle; chart **month+year** axis; transaction history presentation cleanup; **UI polish**.

**Planning artifacts:** [.planning/REQUIREMENTS.md](REQUIREMENTS.md), [.planning/ROADMAP.md](ROADMAP.md) (Phases 6–8).  
**Implementation stance:** **Brownfield only** — extend the existing app and the improvements already agreed (v1.1 requirements **plus** follow-on UX/API items from planning sessions). Do **not** start from scratch; close gaps, verify, and polish.

## Current state

- **Shipped baseline:** **v1.0** (2026-03-21) — Phases 1–5; archives under [.planning/milestones/](milestones/).
- **In progress:** **v1.1 Improvements** — see REQUIREMENTS.md / ROADMAP.md.
- **Stack:** React (Vite) + FastAPI + SQLite/SQLAlchemy; market data via `yfinance`.

## Requirements

### Validated (v1.0)

- ✓ **TRNS / HOLD / MKT / UI / HIST (through HIST-03)** — transaction CRUD, Decimal precision, live prices and FX with cache, portfolio and allocation metrics, dashboard and transaction UI, historical NAV series and chart, stock split handling with API warnings and display toggle.

### Active (v1.1)

- [ ] **v1.1 scope** — See [.planning/REQUIREMENTS.md](REQUIREMENTS.md) (TRNS-06+, MKT-05, HOLD-06, SET-01, LIST-01–02, API-01, UI-06–11).

### Out of scope

- Authentication and user accounts (personal local tool only)
- Docker/CI/CD (manual local development only)
- Real-time trade execution (tracking only)
- Advanced tax reporting/optimization (beyond optional per-trade tax + default rate)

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
| FastAPI | Fast Python with OpenAPI docs. | ✓ Good |
| ILS base currency | Single reporting currency for total value. | ✓ Good |
| Calculated state | Derive positions from transactions for consistency. | ✓ Good |
| Immutable ledger + split adjustment | Preserve audit trail; apply splits in valuation layer. | ✓ Good (v1.0) |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):

1. Requirements invalidated? → Move to Out of Scope with reason  
2. Requirements validated? → Move to Validated with phase reference  
3. New requirements emerged? → Add to Active  
4. Decisions to log? → Add to Key Decisions  
5. “What This Is” still accurate? → Update if drifted  

**After each milestone** (via `/gsd-complete-milestone`):

1. Full review of all sections  
2. Core Value check — still the right priority?  
3. Audit Out of Scope — reasons still valid?  
4. Update Context with current state  

<details>
<summary>Pre–v1.0 milestone notes (collapsed)</summary>

Earlier validated scope included Phases 1–4 under development toward v1.0; Phase 5 (splits) completed the release. See archived requirements for full REQ traceability.

</details>

---
*Last updated: 2026-03-21 — milestone v1.1 “Improvements” initialized*
