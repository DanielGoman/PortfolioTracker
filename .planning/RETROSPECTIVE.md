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

## Cross-milestone trends

| Milestone | Duration note | Theme |
|-----------|----------------|-------|
| v1.0 | Initial build through splits | Core product completeness |
