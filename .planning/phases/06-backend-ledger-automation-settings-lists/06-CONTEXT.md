# Phase 6: Backend — ledger, automation, settings, lists - Context

**Gathered:** 2026-03-21  
**Status:** Ready for planning

<domain>
## Phase Boundary

Extend the data model and APIs so **commission/tax**, **deposits/withdrawals**, **automatic dividends on price refresh** (deduped), **invested capital** on portfolio summary, **settings** (default sell tax rate), **Favorites/Watchlist** persistence + quote APIs, and **`GET /api/search`** are first-class — **without breaking v1.0** valuation and ledger behavior.

Discussion clarified **semantic locks** aligned with **REQUIREMENTS.md** and **existing implementation** where already present.

### User confirmations (2026-03-21)

- **U-01 (approach):** Work is **brownfield** — implement on top of the **current codebase** and **already-discussed** fixes/features (v1.1 scope + additional improvements agreed in session). **Do not** rebuild from scratch.
- **U-02 (dividends):** **Payment date** is **not** required; **ex-dividend series date** from yfinance (per **D-02**) is **confirmed** sufficient.
- **U-03 (lists):** **Cached** list quotes until `refresh=true` or a portfolio refresh updates prices (per **D-14**) is **confirmed** acceptable.

</domain>

<decisions>
## Implementation Decisions

### Dividend deduplication & dates (MKT-05)

- **D-01:** A dividend is considered **already recorded** if there exists a transaction with **`type == "DIVIDEND"`**, same **`ticker`** (uppercase), and same **`date`**. This matches REQ “same ticker + date” and `_dividend_exists` in `services/dividends.py`.
- **D-02:** The **`date`** stored on auto-inserted dividend rows is the **date index from yfinance `Ticker.dividends`** (Yahoo’s dividend series — **ex-dividend style** timing as provided by that API). Planners must **not** reinterpret this as “payment date” unless a future phase explicitly adds pay-date handling.
- **D-03:** Insert only when **`_shares_held_raw_before(ex_date) > 0`** (raw BUY−SELL, no split adjustment for eligibility). Aligns with current `sync_dividends_for_tickers`.
- **D-04:** If Yahoo/yfinance later reports a **different amount** for the same ticker+date, the system **does not** auto-update an existing row; avoiding duplicates takes precedence. **Corrections** are a deferred/backlog concern (manual edit or admin path), not Phase 6 scope.
- **D-05:** Dividend **ILS cash** and stored **`price`/`currency`/`ils_value`** follow the existing pipeline in `dividends.py` (quote currency, ILA storage convention, historical FX for non-ILS quotes).

### Commission, tax, and `ils_value` (TRNS-06, ledger math)

- **D-06:** **`ils_value` is the ledger truth** for cash effects, average cost accumulation, realized P&amp;L on SELL, and portfolio replay. **`commission`** and **`tax`** columns are **additional audit/UI fields** and must **not** be double-applied on top of `ils_value` in `_replay_ledger`.
- **D-07:** **BUY:** `ils_value` = cash spent in ILS **including** commission (notional + commission). **SELL:** `ils_value` = net proceeds in ILS **after** commission and tax. Implemented in `services/txn_ils.py` (`compute_ils_value`).
- **D-08:** Average cost on BUY uses **`new_total_cost = t.ils_value`** (full basis including buy-side commission). Realized P&amp;L on SELL compares **`t.ils_value`** (net sell) to **`eff_shares * avg_cost_ils`**.

### Deposits & withdrawals (TRNS-07, HOLD-06)

- **D-09:** **Invested capital** (`invested_capital_ils`) = **sum of `ils_value` for DEPOSIT** minus **sum of `ils_value` for WITHDRAW** (as in `_replay_ledger`). This is **net external funding** in ILS terms after optional deposit/withdraw commission semantics below.
- **D-10:** **DEPOSIT:** `ils_value` = amount in ILS **minus** optional commission (net credited to portfolio). **WITHDRAW:** `ils_value` = amount in ILS **plus** optional commission (total cash removed). Matches `compute_ils_value` for DEPOSIT/WITHDRAW.
- **D-11:** Cash-flow transactions use ticker normalized to **`CASH`** where the API/schema enforces it (`TransactionCreate` validator). Empty/missing ticker on DEPOSIT/WITHDRAW resolves to **CASH** for persistence consistency.
- **D-12:** Multi-currency deposits/withdrawals use the **same** price + currency + FX path as trades; **`ils_value`** at POST time is what the ledger stores — no separate “face amount” vs “ILS” column beyond existing fields.

### Favorites & watchlist (LIST-01, LIST-02)

- **D-13:** **Storage key:** uppercase ticker; **unique per list kind** `(ticker, list_kind)` — duplicate adds are idempotent (return existing). Same ticker **may** appear on **both** favorites and watchlist.
- **D-14:** **Quote freshness:** list `GET` endpoints accept **`refresh`**; when `true` and the list is non-empty, **force** `MarketService.update_prices_cache` for those tickers before building rows. Default `refresh=false` uses **cached** `MarketPrice` (may be stale until user or portfolio refresh updates cache).
- **D-15:** **No maximum list size** for v1.1 — personal local tool; planner may treat unlimited as acceptable unless product later caps.

### API search (API-01)

- **D-16:** **`GET /api/search`** remains the canonical transaction-UI search (Yahoo-backed symbol/name, equity/ETF filter). Alias under `/api/market/search` is optional and does not change Phase 6 scope.

### Claude's Discretion

- Exact **warning strings** for split/dividend edge cases; **logging** detail when yfinance fails.
- **Migration** ordering/defaults for new SQLite columns (additive-only).
- **OpenAPI** examples for new fields.

</decisions>

<specifics>
## Specific Ideas

- Dividend automation runs on **portfolio** `refresh=true` path (existing `sync_dividends_for_tickers` hook) — keep that integration as the primary trigger.
- **Settings:** single key `default_sell_tax_rate` (or as already implemented in `app_settings`) — 0–1 decimal semantics per REQ.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing Phase 6.**

### Requirements & roadmap
- [.planning/REQUIREMENTS.md](../../REQUIREMENTS.md) — TRNS-06/07, MKT-05, HOLD-06, SET-01, LIST-01/02, API-01
- [.planning/ROADMAP.md](../../ROADMAP.md) — Phase 6 goal, success criteria, requirement mapping

### Implementation anchors (code)
- `backend/app/services/dividends.py` — dedupe rule, ex-date series, shares-held check, ILS conversion
- `backend/app/services/txn_ils.py` — commission/tax/deposit/withdraw semantics for `ils_value`
- `backend/app/api/endpoints/portfolio.py` — `_replay_ledger` invested capital, deposit/withdraw sums, refresh → dividend sync
- `backend/app/api/endpoints/lists.py` — `refresh` query param, quote row shape
- `backend/app/models.py` — `Transaction`, `TickerListEntry`, `AppSetting` columns
- `backend/app/schemas.py` — `TransactionCreate`, list/search response models

No external product spec beyond project docs — requirements are fully captured in REQUIREMENTS.md + decisions above.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable assets
- **`compute_ils_value`** — single place to extend if commission/tax rules change; keep replay logic using **`ils_value` only**.
- **`sync_dividends_for_tickers`** — extend only with care; dedupe contract is **ticker + DIVIDEND + date**.
- **`crud.add_ticker_to_list` / `list_tickers_for_kind`** — list persistence already idempotent on add.

### Established patterns
- **SQLite** additive migrations via `database.py` / migrations pattern used elsewhere.
- **Decimal** throughout; **uppercase** tickers on validate.

### Integration points
- **Portfolio `refresh=true`** must remain the orchestration point for **prices → dividends → history recalc** (see `read_portfolio`).
- **Cash balance** (`crud.get_cash_balance`) sums signed `ils_value` by type — new types or double-counting would break the dashboard.

</code_context>

<deferred>
## Deferred Ideas

- **Auto-update** auto-dividend rows when Yahoo revises historical amounts (same date).
- Explicit **pay date** vs **ex date** modeling if product requires tax reporting fidelity.
- **Max list size**, list **ordering** (user sort), and **notes per list entry** — not Phase 6.
- **Broker CSV import** (IMP-F01) — see REQUIREMENTS “Future requirements”.

</deferred>

---

*Phase: 06-backend-ledger-automation-settings-lists*  
*Context gathered: 2026-03-21*
