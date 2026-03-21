import React from 'react';
import type { PortfolioSummary } from '../../api/client';
import { TrendingUp, TrendingDown, Wallet, BarChart3 } from 'lucide-react';
import { formatIls } from '../../utils/currencyFormat';

interface SummaryCardsProps {
  summary: PortfolioSummary;
}

const SummaryCards: React.FC<SummaryCardsProps> = ({ summary }) => {
  const formatCurrency = (val: number) => formatIls(val);
  
  const formatPct = (val: number) => `${val > 0 ? '+' : ''}${val.toFixed(2)}%`;

  return (
    <div className="summary-grid">
      <div className="card summary-card">
        <div className="card-icon"><BarChart3 size={24} /></div>
        <div className="card-content">
          <label>Total Value</label>
          <div className="value">{formatCurrency(summary.total_value_ils)}</div>
        </div>
      </div>

      <div className={`card summary-card ${summary.total_pnl_ils >= 0 ? 'up' : 'down'}`}>
        <div className="card-icon">
          {summary.total_pnl_ils >= 0 ? <TrendingUp size={24} /> : <TrendingDown size={24} />}
        </div>
        <div className="card-content">
          <label>Total P&L</label>
          <div className="value">{formatCurrency(summary.total_pnl_ils)}</div>
          <div className="sub-value">
            Unrealized: {formatCurrency(summary.unrealized_pnl_ils)} | Realized: {formatCurrency(summary.realized_pnl_ils)}
          </div>
          <div className="sub-value">Equity only — cash balance is not part of this P&amp;L figure.</div>
        </div>
      </div>

      <div className={`card summary-card ${summary.day_change_ils >= 0 ? 'up' : 'down'}`}>
        <div className="card-icon">
          {summary.day_change_ils >= 0 ? <TrendingUp size={24} /> : <TrendingDown size={24} />}
        </div>
        <div className="card-content">
          <label>Day Change</label>
          <div className="value">{formatCurrency(summary.day_change_ils)}</div>
          <div className="sub-value">{formatPct(summary.day_change_pct)}</div>
        </div>
      </div>

      <div className="card summary-card">
        <div className="card-icon"><Wallet size={24} /></div>
        <div className="card-content">
          <label>Cash Balance</label>
          <div className="value">{formatCurrency(summary.cash_balance_ils)}</div>
        </div>
      </div>
    </div>
  );
};

export default SummaryCards;
