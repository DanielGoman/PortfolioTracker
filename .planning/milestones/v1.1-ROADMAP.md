# Roadmap: PortfolioTracker

**Active milestone:** **v1.1 — Improvements** (Phases 6–8).  
**Prior shipped:** v1.0 — Phases 1–5 ([.planning/milestones/v1.0-ROADMAP.md](milestones/v1.0-ROADMAP.md)).

---

## Phase breakdown (v1.1)

### Phase 6: Backend — ledger, automation, settings, lists

**Goal:** Extend the data model and APIs so dividends, fees, cash flows, settings, and curated lists are first-class without breaking v1.0 behavior.

| Requirement | Notes |
|-------------|--------|
| TRNS-06, TRNS-07 | Migrations safe for SQLite; POST/GET transactions include new fields; ILS math includes commission/tax semantics. |
| MKT-05 | Run dividend sync on portfolio price refresh; dedupe by ticker + date. |
| HOLD-06 | `invested_capital_ils` on portfolio summary. |
| SET-01 | `GET`/`POST /api/settings`. |
| LIST-01, LIST-02 | Persistence + list endpoints + quote enrichment. |
| API-01 | `GET /api/search` (alias acceptable alongside `/api/market/search`). |

**Success criteria**

1. Automated tests (or manual checklist) cover new transaction fields and cash-flow types without data loss on migrate.
2. Refreshing prices can insert new dividend rows once; repeat refresh does not duplicate the same ex-/pay date.
3. Settings and both lists are readable/writable via API and survive restart.
4. Search endpoint returns equity/ETF matches for partial symbol or name queries.

---

### Phase 7: Frontend — flows, holdings, chart, history

**Goal:** Match the new APIs with focused UX: separate trade vs cash modals, lists pages, and clearer portfolio readouts.

| Requirement | Notes |
|-------------|--------|
| UI-06, UI-11 | Buy/Sell + Deposit/Withdraw modals; quote currency; search; date picker; sell tax default from settings. |
| UI-07, UI-08, UI-09 | Holdings toggle; chart axis format; transaction table/header cleanup. |

**Success criteria**

1. User can complete a buy, sell, deposit, and withdraw without using removed dividend/interest shortcuts.
2. Holdings P&L and day-change columns toggle together and survive tab refresh only as specified (session storage).
3. Chart x-axis labels read as month + year in en-US style.
4. Transaction list matches header/visibility rules in REQUIREMENTS.md.

---

### Phase 8: Polish & verification

**Goal:** Visual consistency, accessibility touches, and regression confidence for v1.1.

| Requirement | Notes |
|-------------|--------|
| UI-10 | Spacing, type scale, cards/tables, button variants, accent discipline. |

**Success criteria**

1. No regressions in v1.0 flows: portfolio load, refresh, history ranges, split raw/adjusted toggle, allocation view.
2. Light/dark readability maintained; focus states visible on primary actions.
3. README or UAT notes updated if setup changed (e.g. new frontend dependency).

---

## Milestones reference

- ✅ **v1.0** — Phases 1–5 (shipped 2026-03-21)
- 🚧 **v1.1 Improvements** — Phases 6–8 (this file)

---
*Last updated: 2026-03-21 — v1.1 roadmap created (`/gsd-new-milestone improvements`)*
