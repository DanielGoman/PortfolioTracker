# PortfolioTracker

## What This Is

A local-first, personal investment portfolio tracker for stocks and ETFs. It tracks transactions, calculates current holdings, provides P&L analysis, and visualizes allocation and historical value over time.

## Core Value

Users can see their real-time portfolio value, P&L, and asset allocation in a clean, minimal dashboard that converts multi-currency holdings into a single ILS base currency.

## Requirements

### Validated

- Multi-currency transactions, live pricing, ILS conversion, dashboard, history chart, and UI foundation (Phases 1–4).
- **HIST-03 / Phase 5:** Stock splits from Yahoo cached locally; holdings and history are split-adjusted in the calculation layer; ledger rows stay immutable; transaction list can show raw vs split-adjusted figures with holdings disclosure and soft API warnings when split refresh fails.

### Active

- [ ] Ship for daily personal use (operational hardening as you discover needs)

### Out of Scope

- Authentication and user accounts (personal local tool only)
- Docker/CI/CD (manual local development only)
- Real-time trade execution (tracking only)
- Advanced tax reporting/optimization

## Context

- Local-first app running on localhost
- React frontend (Vite) + Python FastAPI backend
- SQLite database via SQLAlchemy
- Data fetched from yfinance (Yahoo Finance API)
- No historical data storage for holdings (calculated from transactions)

## Constraints

- **Tech Stack**: React, FastAPI, SQLite, SQLAlchemy, yfinance, Recharts.
- **Environment**: Localhost development only.
- **Budget**: Using free APIs (yfinance).
- **Concurrency**: Local single-user access.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| SQLite | Simple, local-first database, no setup required. | ✓ Good |
| FastAPI | Fast, modern Python backend with automatic OpenAPI docs. | ✓ Good |
| ILS Base Currency | User preference for total value reporting. | ✓ Good |
| Calculated State | Ensures consistency by deriving state from transaction history. | ✓ Good |

---
*Last updated: 2026-03-21 after Phase 5 (splits) execution*
