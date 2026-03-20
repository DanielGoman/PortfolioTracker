# Research Summary: PortfolioTracker

**Domain:** Personal Investment Portfolio Tracker
**Researched:** 2026-03-20
**Overall confidence:** HIGH

## Executive Summary

The research confirms that a **Transaction-Ledger Architecture** is the most robust way to build a personal portfolio tracker. By treating transactions as the immutable source of truth, the system can derive the portfolio state (holdings, cost basis, splits) for any point in time. 

Key challenges such as **Multi-currency support** and **Stock splits** are handled through a transformation layer. For multi-currency, the app will store nominal trade-time FX rates and fetch current/historical rates for reporting in ILS. For splits, the system will apply adjustment factors dynamically during calculation, ensuring that original transaction records remain untouched for auditability.

Using **yfinance** as a primary data source is viable but requires careful handling of its `auto_adjust` feature to ensure consistency with user-entered nominal transaction prices. A local SQLite database will serve as both the transaction log and a cache for market data to improve performance and respect API limits.

## Key Findings

**Stack:** FastAPI + SQLite + React + yfinance. Focus on `Decimal` for precision.
**Architecture:** Transaction-Ledger (Events-to-State projection). Immutable history.
**Critical pitfall:** Avoiding `float` types and never mutating transaction history for corporate actions (splits).

## Implications for Roadmap

Based on research, suggested phase structure:

1. **Core Transaction Layer** - Establish the source of truth first.
   - Addresses: Transaction Log, Basic CRUD, SQLite Schema.
   - Avoids: Data inconsistency by setting the "immutable history" pattern early.

2. **Holdings & Market Integration** - Connect to real-time value.
   - Addresses: yfinance integration, ILS conversion, current value calculation.
   - Rationale: Provides immediate value without the complexity of historical series.

3. **Corporate Actions (Splits)** - Finalize accuracy for long-term holdings.
   - Addresses: Automatic split adjustment, corporate action caching.
   - Rationale: Essential for accurate P&L on historical positions.

4. **Historical Visualizations** - Computational layer.
   - Addresses: Point-in-time state calculation, Recharts integration.
   - Rationale: High complexity due to caching/batch-processing of historical prices.

**Phase ordering rationale:**
- Starting with the transaction log ensures data integrity. Moving to "Current State" next provides immediate utility. Historical charts and split logic are added as enhancements to a stable core.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Standard choices for this domain and tech-stack. |
| Features | HIGH | Standard portfolio tracker expectations. |
| Architecture | HIGH | Proven "ledger" pattern used by finance industry. |
| Pitfalls | MEDIUM | Domain-specific edge cases (like ticker changes) might still surface. |

## Gaps to Address

- **Performance with Large Histories**: SQLite is fine for thousands of transactions, but the "calculate daily state on the fly" for 5+ years of daily data might need snapshots.
- **Data Source Resilience**: If yfinance stops working or changes its API, a fallback (e.g., Alpha Vantage) will be needed.
