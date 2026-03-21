# Phase 5: Corporate Actions (Splits) - Discussion Log

> **Audit trail only.** Decisions live in `05-CONTEXT.md`.

**Date:** 2026-03-21
**Phase:** 5 — Corporate Actions (Splits)
**Areas discussed:** Split source, cache policy, adjustment scope, transaction UI, split types, error handling, holdings UI, phase boundary

---

## Q1 — Source of truth

| Option | Description | Selected |
|--------|-------------|----------|
| a | yfinance / Yahoo only | ✓ |
| b | Yahoo + manual override | |
| c | Manual only | |

**User's choice:** a

---

## Q2 — When to refresh cache

| Option | Description | Selected |
|--------|-------------|----------|
| a | On portfolio/history load if empty or stale | ✓ |
| b | Explicit refresh only | |
| c | Once per ticker until missing | |

**User's choice:** a

---

## Q3 — Staleness TTL

| Option | Description | Selected |
|--------|-------------|----------|
| a | 7 days | ✓ |
| b | 30 days | |
| c | Never expire (only if missing) | |
| d | Implementer default | |

**User's choice:** a

---

## Q4 — Where adjustment applies

| Option | Description | Selected |
|--------|-------------|----------|
| a | Holdings only | |
| b | History only | |
| c | Both | ✓ |

**User's choice:** c

---

## Q5 — Transaction list

| Option | Description | Selected |
|--------|-------------|----------|
| a | Always raw | |
| b | Raw + indicator | |
| c | Toggle raw / normalized | ✓ |

**User's choice:** c

---

## Q6 — Reverse / odd ratios

| Option | Description | Selected |
|--------|-------------|----------|
| a | Same pipeline for all Yahoo types | ✓ |
| b | Forward only v1 | |
| c | Implementer decides | |

**User's choice:** a

---

## Q7 — Bad/missing data

| Option | Description | Selected |
|--------|-------------|----------|
| a | Skip + log, no UI error | |
| b | Skip + log + soft UI warning | ✓ |
| c | Hard fail load | |

**User's choice:** b

---

## Q8 — Holdings disclosure

| Option | Description | Selected |
|--------|-------------|----------|
| a | Silent | |
| b | Tooltip / subtitle | |
| c | Explicit column/badge/label | ✓ |

**User's choice:** c

---

## Q9 — Phase boundary

| Option | Description | Selected |
|--------|-------------|----------|
| a | Splits only | ✓ |
| b | Also other corporate actions | |

**User's choice:** a

---

## Deferred ideas

- Manual overrides, dividends, mergers, ticker changes (explicitly out of scope).
