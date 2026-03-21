# Retrospective: PortfolioTracker

Living notes across milestones. Add a new section when each milestone ships.

## Milestone: v1.0 — Release

**Shipped:** 2026-03-21  
**Phases:** 5 | **Plans:** 14 (across roadmap; execution artifacts in v0.9 archive + phase 05)

### What was built

End-to-end personal portfolio tracker: ledger, Yahoo-backed pricing and FX, ILS reporting, dashboard and charts, daily history reconstruction, and split-aware valuation with raw/adjusted transaction views.

### What worked

- Transaction-led architecture kept holdings and history consistent.
- GSD phase plans + pytest/Vitest verification caught regressions early.
- Archiving older phases under `v0.9-phases` kept the active `phases/` folder small for Phase 5.

### What was inefficient

- Requirements checklist in `REQUIREMENTS.md` lagged behind shipped UI/HIST items until milestone close (corrected in archive).
- Some real-world edge cases (e.g. ILA agorot vs shekel quotes, history staleness) surfaced after initial “complete” markers — worth explicit REQ/UAT in v1.1.

### Patterns established

- Decimal everywhere for money; ILA as agorot in the API with documented UI hints.
- `HistoryService.recalculate_history` after material valuation rule changes or refresh flows.

### Key lessons

- Align requirements checkboxes with roadmap completion before calling the milestone done, or treat the archive as the source of truth at ship time.
- Optional UAT items (e.g. conditional split-warning banner) should stay visible in verification docs for the next milestone.

---

## Milestone: v1.1 — Improvements

**Shipped:** 2026-03-21  
**Phases:** 3 (6–8) | **Plans:** 3

### What was built

Ledger and API extensions (commission/tax, cash movements, invested capital, dividend sync on refresh, settings, favorites/watchlist, search); frontend split between trade and cash modals, holdings P&L toggle, chart axis formatting, list views; CSS token polish and accessibility-focused button/focus work (UI-10).

### What worked

- Brownfield plans reused existing pytest/Vitest habits; backend list and settings endpoints stayed thin and testable.
- Automating dividends on refresh removed a whole class of manual UI while keeping dedupe rules explicit.

### What was inefficient

- Phases 6–7 shipped without `*-SUMMARY.md` files, so milestone tooling under-reported accomplishments until filled manually in MILESTONES.md.
- UI-10 verification leaned on docs and automation while formal human UAT sign-off was still open at tag time.

### Patterns established

- Prefer `--space-*` / `--font-size-*` tokens for layout and headings where values align to the shared scale.
- Keep “optional human UAT” items visible in phase UAT docs when tagging if sign-off lags implementation.

### Key lessons

- Run `roadmap analyze` before `milestone complete`; backfill SUMMARY files or accept explicit gaps in MILESTONES.md.
- If traceability says “UAT pending human,” either finish UAT before tag or record the gap under shipped milestones.

---

## Cross-milestone trends

| Milestone | Duration note | Theme |
|-----------|----------------|-------|
| v1.0 | Initial build through splits | Core product completeness |
| v1.1 | Single-day planning/execute close | Operational realism + UX polish on v1.0 base |
