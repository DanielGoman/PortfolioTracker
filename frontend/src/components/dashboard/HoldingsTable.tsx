import React from 'react';
import type { Position } from '../../api/client';
import { formatIls } from '../../utils/currencyFormat';

interface HoldingsTableProps {
  positions: Position[];
}

const HoldingsTable: React.FC<HoldingsTableProps> = ({ positions }) => {
  const formatCurrency = (val: number) => formatIls(val);
  
  const formatNumber = (val: number) => 
    new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(val);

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
              <th>Avg Cost (ILS)</th>
              <th>Price (ILS)</th>
              <th>Value (ILS)</th>
              <th>Unrealized P&L</th>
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
                <td className={pos.unrealized_pnl >= 0 ? 'up' : 'down'}>
                  {formatCurrency(pos.unrealized_pnl)}
                </td>
                <td className={pos.day_change >= 0 ? 'up' : 'down'}>
                  {formatCurrency(pos.day_change)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default HoldingsTable;
