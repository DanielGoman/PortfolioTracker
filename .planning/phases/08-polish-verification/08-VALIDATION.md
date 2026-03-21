---
phase: 08
slug: polish-verification
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-21
---

# Phase 08 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | vitest 4.x (frontend); pytest (backend — unchanged this phase) |
| **Config file** | `frontend/vite.config.ts` (Vitest) |
| **Quick run command** | `cd frontend && npm test -- --run` |
| **Full suite command** | `cd frontend && npm test -- --run && npm run build` |
| **Estimated runtime** | ~30–90 seconds |

---

## Sampling Rate

- **After every task commit:** `cd frontend && npm test -- --run` (full frontend suite is acceptable given size)
- **After every plan wave:** `npm test -- --run` **and** `npm run build`
- **Before `/gsd-verify-work`:** Full suite green + manual checklist started
- **Max feedback latency:** 120 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| Wave 1 (tokens) | 01 | 1 | UI-10 | build | `cd frontend && npm run build` | ✅ | ⬜ pending |
| Wave 2 (spacing) | 01 | 1 | UI-10 | build | `cd frontend && npm run build` | ✅ | ⬜ pending |
| Wave 3 (buttons/PnL) | 01 | 1 | UI-10 | vitest+build | `cd frontend && npm test -- --run && npm run build` | ✅ | ⬜ pending |
| Wave 4 (UAT/REQ) | 01 | 1 | UI-10 | vitest+build+manual | `npm test -- --run && npm run build` + 08-UAT.md | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] Existing Vitest + Vite infrastructure — already present
- [ ] No new Wave 0 install unless a task adds a dependency (then update README)

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| v1.0 flows + chart ranges | ROADMAP Phase 8 | Full UX | Portfolio load, refresh, history range buttons, split raw/adjusted, allocation view |
| Focus visibility | ROADMAP Phase 8 | Browser | Tab to primary buttons/links; focus ring visible in dark theme |
| Light/dark readability | ROADMAP Phase 8 | Visual | Spot-check cards/tables after token changes |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or manual row above
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 120s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
