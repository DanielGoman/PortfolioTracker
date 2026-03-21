# Phase 8 — RESEARCH

**Status:** Complete  
**Date:** 2026-03-21

## RESEARCH COMPLETE

### Summary

Phase 8 is **brownfield UI polish** on the existing **Vite + React** stack with **global CSS** (`variables.css` + `main.css`). Tokens today live primarily in **`frontend/src/styles/variables.css`** (`:root` — `--accent-mint`, `--pnl-up`, `--pnl-down`, card/sidebar backgrounds, radii). UI-10 work should **extend variables** with a **documented type/spacing scale**, then **tighten** card/table/button rules in **`main.css`** (and minimal TSX class tweaks if needed) **without** changing API contracts.

**Regression:** Re-run **`npm test -- --run`** and **`npm run build`** in `frontend`; manual pass over flows listed in **Phase 7 UAT** and roadmap Phase 8 success criteria. No new backend pytest required unless a task accidentally touches backend (should not).

### Pitfalls

- **Mint vs P&amp;L:** grep for `accent-mint`, `text-mint`, or arbitrary `green` classes on P&amp;L cells — redirect to **`pnl-up` / `pnl-down`** semantics per CONTEXT D-03.
- **shadcn variants:** changing `Button` cva defaults affects the whole app — prefer **explicit variant** at call sites over global default drift unless CONTEXT explicitly allows.
- **Dark/light:** `variables.css` sets `color-scheme: dark`; verify any new text tokens maintain contrast on `--bg-card` and `--bg-main`.

### Dependencies

- **UI-10** is the only mapped requirement for this phase (**REQ trace:** UI-10).

---

## Validation Architecture

Phase 8 validation is **hybrid**: **automated** gates (`vitest`, `vite build`) on every wave plus **manual** checklist for accessibility and full flows (focus rings, light/dark spot-check).

| Dimension | Approach |
|-----------|----------|
| Unit / component | Vitest for any **changed** shared component with existing or new minimal tests |
| Build | `npm run build` must exit 0 |
| Manual | Keyboard focus on primary actions; dashboard + lists + modals smoke |

**Feedback loop:** After each plan wave, run `cd frontend && npm test -- --run && npm run build`. Document manual results in **`08-UAT.md`** when phase completes.
