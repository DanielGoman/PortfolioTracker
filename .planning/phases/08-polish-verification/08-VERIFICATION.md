---
status: human_needed
phase: 08-polish-verification
verified: 2026-03-21
---

# Phase 8 verification: Polish & verification

## Goal (ROADMAP)

Visual consistency, accessibility touches, and regression confidence for v1.1 (UI-10 and v1.0 flow bar).

## Must-haves (from 08-01-PLAN)

| Item | Evidence |
|------|------------|
| Type + spacing token scale commented and defined in `variables.css` | `--space-*`, `--font-size-*`, `--line-height-*` after `--transition-speed` |
| `main.css` uses tokens on body, page title, sidebar title, card titles | `body` font/line-height; `.top-header h1`; `.sidebar-header h2`; `.card h3` |
| Cards, tables, layout surfaces use spacing tokens | `.card`, `.summary-grid`, `.dashboard-main-grid`, `.content-scroll-area`, `.top-header`, `.holdings-table th/td`, `.list-page-toolbar`, `.modal-header`/`.modal-form`, `.transaction-controls` |
| Button matrix documented; outline, ghost, close; focus-visible on listed controls | Comment block above `/* Buttons */`; `.btn.outline`, `.btn.ghost`, `.btn-close`; `:focus-visible` includes refresh, txn-view, stepper, icon-toggle, close |
| Total P&L uses P&L colors, not accent mint | `.summary-card.up/.down` rules for `.card-content .value` and `.summary-inline-pct` |
| Automated regression | `cd frontend && npm test -- --run` — 15 tests passed; `npm run build` OK |
| UAT artifact + REQUIREMENTS | `08-UAT.md` created; `[x] **UI-10**` in REQUIREMENTS.md |

## Automated checks

- `cd frontend && npm test -- --run` — pass (2026-03-21).
- `cd frontend && npm run build` — pass.
- `cd backend && python -m pytest app/tests -q` — 57 passed (regression gate).

## Human verification

Complete items in `.planning/phases/08-polish-verification/08-UAT.md`:

1. **UI-10 manual** — Tab through sidebar Buy/Deposit, Refresh Prices, modal submit, close control; confirm mint focus rings.
2. **Regression** — Spot-check portfolio load, refresh, holdings toggle (`pt_holdings_metric_mode`), chart ranges and raw/adjusted, allocation, transaction history, modals, Favorites/Watchlist.
3. **Light/dark readability** — Dark-first contrast on cards/tables/body/summary; note pass/fail in UAT.

When satisfied, set `status: complete` in `08-UAT.md` frontmatter.

## Gaps

None in automated scope; human UAT rows still **pending** until signed off above.
