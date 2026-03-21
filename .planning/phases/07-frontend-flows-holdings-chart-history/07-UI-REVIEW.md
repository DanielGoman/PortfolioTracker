# Phase 7 — UI Review

**Audited:** 2025-03-21  
**Baseline:** Abstract 6-pillar standards (no `*-UI-SPEC.md` in phase folder)  
**Execution context:** `07-01-PLAN.md`, `07-UAT.md`, `07-CONTEXT.md`  
**Note:** No `*-SUMMARY.md` in this phase directory; audit is **code-forward** against implemented Phase 7 surfaces (dashboard chart/holdings, transactions, modals, lists).

**Screenshots:** Not captured (no automated capture in this run; **code-only** review). Re-verify contrast and density in browser if needed.

---

## Pillar Scores

| Pillar | Score | Key Finding |
|--------|-------|-------------|
| 1. Copywriting | 3/4 | Domain-specific labels and hints; a few generic error/loading strings remain. |
| 2. Visuals | 3/4 | Clear card/table hierarchy; chart reads as dashboard focal point; some controls rely on `title` without `aria-label`. |
| 3. Color | 3/4 | Strong token layer in `variables.css`; **PortfolioChart** duplicates palette with inline hex / SVG stops. |
| 4. Typography | 3/4 | Coherent scale via `main.css` (rem); system font stack; no runaway size explosion. |
| 5. Spacing | 3/4 | Modals and cards use consistent padding; chart tooltip uses inline spacing vs shared tokens. |
| 6. Experience Design | 4/4 | Loading/error/empty paths, form validation, **ConfirmModal** for destructive actions, refresh flows. |

**Overall: 19/24**

---

## Top 3 Priority Fixes

1. **Chart colors off-token** — Theme tweaks won’t fully propagate to the history chart until Recharts / tooltip styles use CSS variables (or a shared TS theme object). **Fix:** map `#1a1a1a`, `#00ffc2`, `#333`, etc. in `PortfolioChart.tsx` to `var(--bg-card)`, `var(--accent-mint)`, `var(--border-color)`.

2. **Row delete control a11y** — Per-row trash uses `title="Delete Transaction"` only (`TransactionList.tsx`). **Fix:** add `aria-label="Delete transaction"` (and keep `title` if desired) for screen readers and voice control.

3. **Mixed copy tone** — Strings like `Refreshing...` vs `Saving…` (ellipsis style) and `Failed to…` patterns are fine but slightly inconsistent. **Fix:** one pass for punctuation + tone in `TransactionList`, `BuySellModal`, `DepositWithdrawModal` error strings.

---

## Detailed Findings

### Pillar 1: Copywriting (3/4)

**Strengths**

- Section title **Transaction History** matches product language (`TransactionList.tsx`).
- Holdings footnote explains toggle behavior and session scope (`HoldingsTable.tsx`).
- Buy/Sell hints distinguish Yahoo ILS vs ILA agorot vs USD (`BuySellModal.tsx`).
- Tax hints describe percent vs fixed amount without jargon overload.

**Gaps**

- Generic fallbacks: e.g. `Failed to add transaction. Check your inputs.` — acceptable but not differentiated by error type.
- Empty state `No transactions found matching your criteria.` is clear; could add one-line “adjust filter” cue (optional).

### Pillar 2: Visuals (3/4)

**Strengths**

- Dashboard: summary grid → chart → holdings reads top-to-bottom.
- Type badges + icons in transaction rows reinforce scanability.
- Segmented controls (trade type, deposit flow, tax mode) group related choices.

**Gaps**

- `btn-delete` row actions: icon-only with `title` — see Top fix #2.
- Range + view-mode toggles on chart are small targets; acceptable on desktop, tight on mobile (not fully validated without screenshot pass).

### Pillar 3: Color (3/4)

**Strengths**

- Global dark theme: `--bg-*`, `--text-*`, `--accent-mint`, `--pnl-up` / `--pnl-down` (`variables.css`).
- Buy/Deposit vs Sell/Withdraw segment states use semantic green/red tints (`main.css` + modals).

**Gaps**

- `PortfolioChart.tsx`: tooltip JSX and gradient/axis/grid strokes use **hardcoded** hex; risks drift from `variables.css` and harder theming.
- Allocation donut `COLORS` array is intentional chart palette — document as “data viz exception” if you add a design doc later.

### Pillar 4: Typography (3/4)

**Strengths**

- Labels use secondary/muted hierarchy (`.form-group label`, `.subtle`).
- Table headers and card titles are distinguishable from body.

**Gaps**

- Many one-off `font-size` rules in `main.css`; still bounded (mostly 0.8–1.35rem). A future UI-SPEC could cap the scale explicitly.

### Pillar 5: Spacing (3/4)

**Strengths**

- Modal header/form/footer rhythm is consistent (`transaction-modal` pattern).
- Card padding and table wrappers align across dashboard and transactions.

**Gaps**

- Inline `style={{ textAlign: 'center', padding: '2rem' }}` on empty transaction row — prefer a class for consistency.
- Chart custom tooltip inline `padding: '12px'` — minor token drift.

### Pillar 6: Experience Design (4/4)

**Strengths**

- **ConfirmModal** for single delete and delete-all (`TransactionList.tsx`).
- Loading states: chart, lists, transactions (`PortfolioChart`, pages).
- Form errors surfaced in modals; disabled submit while saving.
- Session-backed holdings metric mode (documented in UI copy).

**Gaps**

- None material for Phase 7 scope; global Error Boundary not audited here.

---

## Registry Safety

**Skipped:** `components.json` not present (no shadcn registry in this project).

---

## Files Audited (Phase 7 scope + shared dependencies)

| Area | Paths |
|------|--------|
| Chart / dashboard | `frontend/src/components/dashboard/PortfolioChart.tsx`, `PortfolioChart.test.tsx`, `HoldingsTable.tsx`, `HoldingsTable.test.tsx`, `SummaryCards.tsx`, `AllocationDonut.tsx` |
| Transactions | `frontend/src/components/transactions/TransactionList.tsx`, `TransactionList.test.tsx` |
| Modals | `frontend/src/components/shared/BuySellModal.tsx`, `DepositWithdrawModal.tsx`, `ConfirmModal.tsx`, `DatePickerField.tsx` |
| Layout / lists | `frontend/src/components/layout/Sidebar.tsx`, `lists/FavoritesPage.tsx`, `lists/WatchlistPage.tsx` |
| Tokens / chrome | `frontend/src/styles/variables.css`, `frontend/src/styles/main.css` (segmented controls, modals, tables) |
| Currency display | `frontend/src/utils/currencyFormat.ts`, `frontend/src/components/shared/CurrencyPartsText.tsx` |

---

## UI REVIEW COMPLETE

Phase **07-frontend-flows-holdings-chart-history** — Overall **19/24**.  
No blocking visual regressions identified in code review; address Top 3 for polish and maintainability.
