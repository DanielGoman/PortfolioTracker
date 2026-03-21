# Phase 5: Corporate Actions (Splits) - Context

**Gathered:** 2026-03-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Implement **automatic stock split handling** (HIST-03): split data from **Yahoo/yfinance only**, cached locally, applied in the **calculation layer** without mutating stored transactions. Adjust **current holdings** and **portfolio history** reconstruction. **UI:** transaction list **toggle** (raw vs split-normalized), holdings show **explicit** split-adjusted labeling. **Out of scope for Phase 5:** dividends, mergers, ticker changes, manual split overrides.

</domain>

<decisions>
## Implementation Decisions

### Split source
- **D-01:** Split events come from **yfinance / Yahoo only** — no manual split entry or override in Phase 5.

### Cache refresh & staleness
- **D-02:** Refresh split cache when loading **portfolio** or **history** if cache is **empty or stale**.
- **D-03:** **Stale = 7 days** since last successful fetch for that ticker’s split data (then refetch on next portfolio/history load that needs it).

### Where adjustment applies
- **D-04:** Split factors apply to **both** (1) **current holdings** (shares, average cost, derived P&L) and (2) **portfolio history** / daily NAV reconstruction used for charts.

### Transaction list UI
- **D-05:** Ledger rows remain **immutable** (as entered). The transaction list offers a **toggle** between **raw** (as stored) and **split-normalized** display.

### Split types
- **D-06:** **Single pipeline** for all Yahoo-reported split types: **forward, reverse, and non-integer ratios** (e.g. 3-for-2).

### Bad or missing data
- **D-07:** On missing, invalid, or conflicting split rows: **skip** the bad data, **log** server-side, and surface a **soft UI warning** (non-blocking).

### Holdings UI
- **D-08:** Holdings table uses **explicit** disclosure that values are split-adjusted — **column, badge, or label** (e.g. “Adj. shares”), not silent-only.

### Phase scope
- **D-09:** Phase 5 is **stock splits only**; other corporate actions are **deferred**.

### Claude's Discretion
- Exact API shape for warnings, toggle default (raw vs normalized), copy for badges/tooltips, and low-level validation rules for “garbage” split rows.
- Precise cache schema and batching with existing `market` / `history` services.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements & roadmap
- `.planning/REQUIREMENTS.md` — **HIST-03** (automatic split handling for share counts and cost basis).
- `.planning/ROADMAP.md` — Phase 5 success criteria (detect/apply splits; accurate after simulated split).

### Architecture & pitfalls
- `.planning/research/ARCHITECTURE.md` — Transaction-led split adjustment; **do not mutate** transaction history; split cache / ratio application after trade date.
- `.planning/research/PITFALLS.md` — Split-adjusted prices vs user-entered history; fractional share rounding.

### Prior phase context
- `.planning/milestones/v0.9-phases/01-core-transaction-layer/01-CONTEXT.md` — Immutable ledger, Decimal, splits explicitly Phase 5.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable assets
- `backend/app/services/market.py` — natural place to fetch and normalize Yahoo corporate actions and align with existing price/FX caching patterns.
- `backend/app/api/endpoints/portfolio.py` — live holdings / P&L reconstruction; split layer plugs in here.
- `backend/app/services/history.py` — daily ledger replay for `portfolio_history`; must apply same split logic as portfolio.

### Established patterns
- **ILA/agorot** and **`ils_value`** semantics elsewhere — split logic adjusts **shares** and **per-share cost** in derivation; keep ILS aggregation consistent with existing rules.

### Integration points
- Portfolio GET and history recalculation paths; optional alignment with any `refresh=True` market refresh flow when implementing cache refresh triggers.

</code_context>

<specifics>
## Specific Ideas

- User chose **visible** split handling: toggle on transactions + explicit labels on holdings + soft warnings when data is bad.

</specifics>

<deferred>
## Deferred Ideas

- Manual split overrides or non-Yahoo sources.
- Dividends, mergers, spinoffs, ticker/symbol changes.
- Any corporate action beyond **stock splits** as defined by Yahoo data.

</deferred>

---

*Phase: 05-corporate-actions-splits*
*Context gathered: 2026-03-21*
