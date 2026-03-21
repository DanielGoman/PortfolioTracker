---
phase: 05
slug: corporate-actions-splits
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-21
---

# Phase 05 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.x (backend), vitest 4.x (frontend) |
| **Config file** | `backend` — pytest default; `frontend` — vitest in vite.config |
| **Quick run command** | `cd backend && python -m pytest app/tests/test_splits.py -q` (after W0) |
| **Full suite command** | `cd backend && python -m pytest app/tests/ -q` then `cd frontend && npm test -- --run` |
| **Estimated runtime** | ~15–45 seconds |

---

## Sampling Rate

- **After every task commit:** Run targeted pytest for touched modules
- **After every plan wave:** Full backend + frontend suites
- **Before `/gsd-verify-work`:** Full suite green
- **Max feedback latency:** 60 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 05-01-01 | 01 | 1 | HIST-03 | unit | `pytest app/tests/test_split_model.py` | ⬜ W0 | ⬜ pending |
| 05-01-02 | 01 | 1 | HIST-03 | unit | `pytest app/tests/test_split_fetch.py` | ⬜ W0 | ⬜ pending |
| 05-02-01 | 02 | 2 | HIST-03 | integration | `pytest app/tests/test_portfolio_splits.py` | ⬜ W0 | ⬜ pending |
| 05-02-02 | 02 | 2 | HIST-03 | integration | `pytest app/tests/test_history_splits.py` | ⬜ W0 | ⬜ pending |
| 05-03-01 | 03 | 3 | HIST-03 | unit/api | `pytest` + `vitest` | ⬜ W0 | ⬜ pending |

---

## Wave 0 Requirements

- [ ] `backend/app/tests/test_split_model.py` — model + migration smoke
- [ ] `backend/app/tests/conftest.py` — extend if needed for split fixtures
- [ ] Existing pytest infrastructure — already present

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Yahoo live splits for real ticker | HIST-03 | Network + data variability | After deploy: hold `ESLT.TA` or `AAPL`, confirm cache rows and UI warning if offline |

---

## Validation Sign-Off

- [ ] All tasks have automated verify or manual table entry
- [ ] Sampling continuity maintained
- [ ] No watch-mode flags
- [ ] `nyquist_compliant: true` set when phase verified

**Approval:** pending
