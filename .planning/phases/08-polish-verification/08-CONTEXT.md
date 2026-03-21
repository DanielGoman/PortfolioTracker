# Phase 8: Polish & verification — Context

**Gathered:** 2026-03-21  
**Status:** Ready for planning  
**Source:** Discuss-phase (gray areas A–D) + [.planning/ROADMAP.md](../../ROADMAP.md) Phase 8

<domain>
## Phase Boundary

Deliver **UI-10**: cross-app **spacing**, **typography hierarchy**, **card/table** styling, **button variant** consistency, and **accent vs semantic P&amp;L** discipline — without breaking v1.0/v1.1 flows.

**Regression bar (from roadmap):** v1.0 flows remain sound (portfolio load, refresh, history ranges, split raw/adjusted toggle, allocation); **light/dark** readability; **focus** visible on primary actions; **README** or **UAT** updated only if setup/deps change.

**Out of scope:** New product features, backend API changes, full design-system rewrite, blanket visual regression snapshots unless a specific fragile surface is identified.

</domain>

<decisions>
## Implementation Decisions

### A — UI-10 depth (typography & spacing)
- **D-01:** Add a **documented type + spacing scale** in [`frontend/src/styles/variables.css`](../../../frontend/src/styles/variables.css) (and/or a short comment block there) — explicit steps/rhythm the app can reference.
- **D-02:** Align **cards**, **tables**, and **headings** to that scale across main surfaces (dashboard, lists, modals where shared patterns apply).

### B — Accent & P&amp;L semantics (Claude default from discuss)
- **D-03:** **Strict separation:** `--accent-mint` (and Tailwind/shadcn mint usage) for **chrome**, **links**, **primary actions**; **P&amp;L up/down** use **`--pnl-up` / `--pnl-down`** (or mapped tokens) only — **do not** use mint for “profit” or positive P&amp;L text.

### C — Buttons (Claude default from discuss)
- **D-04:** **Audit + light fixes** only; document a short **variant matrix** in plan tasks (when **primary / secondary / outline / ghost / destructive / sidebar-soft / icon-only**).
- **D-05:** Refactor call sites that clearly violate the matrix; avoid large token/component rewrites unless trivial.

### D — Regression evidence (Claude default from discuss)
- **D-06:** **Manual UAT** against Phase 7 / v1.0 checklist patterns; **Vitest** (or similar) **only** where a surface is **fragile** and already tested — not mandatory new snapshot suite.
- **D-07:** Update [**README**](../../../README.md) or **[`07-UAT.md`](../07-frontend-flows-holdings-chart-history/07-UAT.md)** / phase UAT only if **install, run, or env** instructions change.

### Claude's Discretion
- Exact token names for the new scale (e.g. `--text-display`, `--space-section`) as long as they are documented and applied consistently.
- Order of screen audits (dashboard first vs lists first).
- Whether to add one focused Vitest for a touched shared component if execution finds ambiguity.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

- [.planning/REQUIREMENTS.md](../../REQUIREMENTS.md) — **UI-10**
- [.planning/ROADMAP.md](../../ROADMAP.md) — Phase 8 goal and success criteria
- [.planning/phases/07-frontend-flows-holdings-chart-history/07-UAT.md](../07-frontend-flows-holdings-chart-history/07-UAT.md) — regression baseline patterns
- `frontend/src/styles/variables.css` — theme tokens (`--accent-mint`, `--pnl-up`, `--pnl-down`, radii)
- `frontend/src/index.css` or global Tailwind entry (if tokens are wired to `@theme`)
- Shared UI: `frontend/src/components/ui/*` (shadcn-style buttons, cards, tables)
- Layout/shell: sidebar and main content wrappers under `frontend/src/components/`

</canonical_refs>

<specifics>
## Specific Ideas

- Phase 7 **deferred UI-10** explicitly; reuse **07-UI-REVIEW.md** (if present) as a non-normative hint list, not a contract.
- Preserve **sessionStorage** holdings metric behavior and **chart** locale behavior while restyling.

</specifics>

<deferred>
## Deferred Ideas

- **IMP-F01–F03** and auth — per REQUIREMENTS “Future / out of scope”.
- New **UI-SPEC.md** for Phase 8 — optional; polish can proceed from this CONTEXT + existing components.

</deferred>

---
*Phase: 08-polish-verification*
