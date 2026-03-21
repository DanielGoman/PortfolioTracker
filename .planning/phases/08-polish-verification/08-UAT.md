---
status: pending
phase: 08-polish-verification
source: 08-01-PLAN.md
---

# Phase 8 — Polish & verification (UAT)

## Automated

`cd frontend && npm test -- --run && npm run build` was run on **2026-03-21** during Phase 8 execution; both exited 0.

## Regression (Phase 7 / v1.0 bar)

1. Portfolio loads; **Refresh Prices** runs without error.
2. Holdings **metric toggle** (ILS vs % of invested) works; preference persists in session storage key `pt_holdings_metric_mode`.
3. Portfolio **history chart**: range control and **raw / adjusted** split toggle behave as before.
4. **Allocation** view and **holdings table** render with expected columns.
5. **Transaction History** section title and column visibility match REQUIREMENTS (no internal IDs in the table).
6. **Buy/Sell** and **Deposit/Withdraw** open from the sidebar and complete a happy-path save (manual).
7. **Favorites** and **Watchlist** pages load and list tooling works (manual).

## UI-10 manual

Using keyboard only: **Tab** to sidebar **Buy / Sell** and **Deposit / Withdraw**, to dashboard **Refresh Prices**, and into a modal’s primary **Save** control. Confirm a visible **focus ring** (mint `outline`) on each focusable control above. Spot-check **modal close** (header **X**) receives focus ring when tabbed.

## Light/dark readability (ROADMAP Phase 8)

The app is **dark-first** (`color-scheme: dark`). After UI-10 token changes, spot-check **cards, tables, body text, and summary values** on `--bg-main` / `--bg-card` for readable contrast (no illegible gray-on-gray). **Pass/fail:** _pending human sign-off._

There is no light-theme toggle yet — document **dark theme only**; confirm no illegible gray-on-gray regressions. If a light theme is added later, re-run this section in both themes.

## D-07 (documentation)

`frontend/package.json` was **not** modified in this phase. **No doc updates required** (README and `07-UAT.md` unchanged).
