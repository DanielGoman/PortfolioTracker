import React, { useCallback, useState } from 'react';
import type { Position, PortfolioSummary } from '../../api/client';
import { formatIlsParts } from '../../utils/currencyFormat';
import { CurrencyPartsText } from '../shared/CurrencyPartsText';

const METRIC_MODE_KEY = 'pt_holdings_metric_mode';

type MetricMode = 'ils' | 'pct';

interface HoldingsTableProps {
  positions: Position[];
  summary: PortfolioSummary;
}

const HoldingsTable: React.FC<HoldingsTableProps> = ({ positions, summary }) => {
  const [metricMode, setMetricMode] = useState<MetricMode>(() => {
    if (typeof sessionStorage === 'undefined') return 'ils';
    const v = sessionStorage.getItem(METRIC_MODE_KEY);
    return v === 'pct' ? 'pct' : 'ils';
  });

  const toggleMetricMode = useCallback(() => {
    setMetricMode((prev) => {
      const next: MetricMode = prev === 'ils' ? 'pct' : 'ils';
      if (typeof sessionStorage !== 'undefined') {
        sessionStorage.setItem(METRIC_MODE_KEY, next);
      }
      return next;
    });
  }, []);

  const denom = summary.invested_capital_ils > 0 ? summary.invested_capital_ils : 0;

  const formatCurrency = (val: number) => <CurrencyPartsText parts={formatIlsParts(val)} />;

  const formatNumber = (val: number) =>
    new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(val);

  const formatPctOfCapital = (val: number) => {
    if (denom <= 0) return '—';
    const pct = (val / denom) * 100;
    return `${pct >= 0 ? '' : '-'}${Math.abs(pct).toFixed(2)}%`;
  };

  if (!positions || positions.length === 0) {
    return (
      <div className="card table-card empty">
        <h3>Current Holdings</h3>
        <div className="empty-state">No active positions</div>
      </div>
    );
  }

  return (
    <div className="card table-card">
      <h3>Current Holdings</h3>
      <p className="holdings-split-note">Share counts are split-adjusted where stock splits apply.</p>
      <div className="table-wrapper">
        <table className="holdings-table">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>
                Shares <span className="split-adj-label">(split-adj.)</span>
              </th>
              <th>Avg Cost (₪)</th>
              <th>Price (₪)</th>
              <th>Value (₪)</th>
              <th>Unrealized P&amp;L</th>
              <th>Day Change</th>
            </tr>
          </thead>
          <tbody>
            {positions.map((pos) => (
              <tr key={pos.ticker} className="table-row">
                <td className="ticker">
                  {pos.ticker}
                  {pos.split_adjusted ? (
                    <span className="badge split-adj-badge" title="Adjusted for stock splits">
                      Split-adj
                    </span>
                  ) : null}
                </td>
                <td>{formatNumber(pos.shares)}</td>
                <td>{formatCurrency(pos.average_cost)}</td>
                <td>{formatCurrency(pos.current_price)}</td>
                <td>{formatCurrency(pos.market_value)}</td>
                <td
                  className={pos.unrealized_pnl >= 0 ? 'up' : 'down'}
                  onClick={toggleMetricMode}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      toggleMetricMode();
                    }
                  }}
                  role="button"
                  tabIndex={0}
                  title="Click to toggle % of invested capital"
                >
                  {metricMode === 'ils' ? formatCurrency(pos.unrealized_pnl) : formatPctOfCapital(pos.unrealized_pnl)}
                </td>
                <td
                  className={pos.day_change >= 0 ? 'up' : 'down'}
                  onClick={toggleMetricMode}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      toggleMetricMode();
                    }
                  }}
                  role="button"
                  tabIndex={0}
                  title="Click to toggle % of invested capital"
                >
                  {metricMode === 'ils' ? formatCurrency(pos.day_change) : formatPctOfCapital(pos.day_change)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="holdings-metric-hint subtle">
        P&amp;L and day change: click either column to toggle between ₪ and % of net invested capital (deposits −
        withdrawals). Resets when you close the tab.
      </p>
    </div>
  );
};

export default HoldingsTable;
