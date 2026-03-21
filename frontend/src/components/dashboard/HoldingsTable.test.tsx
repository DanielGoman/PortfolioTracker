import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, beforeEach } from 'vitest';
import HoldingsTable from './HoldingsTable';
import type { Position, PortfolioSummary } from '../../api/client';

const METRIC_MODE_KEY = 'pt_holdings_metric_mode';

const mockSummary: PortfolioSummary = {
  total_value_ils: 5000,
  unrealized_pnl_ils: 100,
  realized_pnl_ils: 0,
  total_pnl_ils: 100,
  day_change_ils: 5,
  day_change_pct: 0.1,
  cash_balance_ils: 3900,
  invested_capital_ils: 1000,
  total_deposits_ils: 1000,
  total_withdrawals_ils: 0,
};

const mockPositions: Position[] = [
  {
    ticker: 'AAA',
    shares: 10,
    average_cost: 100,
    current_price: 110,
    market_value: 1100,
    unrealized_pnl: 100,
    day_change: 5,
    split_adjusted: true,
  },
];

describe('HoldingsTable', () => {
  beforeEach(() => {
    sessionStorage.clear();
  });

  it('persists pct mode in sessionStorage when toggling via P&L cell (UI-07)', () => {
    render(<HoldingsTable positions={mockPositions} summary={mockSummary} />);

    const toggleCells = screen.getAllByTitle('Click to toggle % of invested capital');
    fireEvent.click(toggleCells[0]);

    expect(sessionStorage.getItem(METRIC_MODE_KEY)).toBe('pct');
    expect(screen.getByText('10.00%')).toBeInTheDocument();
    expect(screen.getByText('0.50%')).toBeInTheDocument();
  });

  it('toggling Day Change cell uses same session key as P&L', () => {
    sessionStorage.setItem(METRIC_MODE_KEY, 'pct');
    render(<HoldingsTable positions={mockPositions} summary={mockSummary} />);

    const toggleCells = screen.getAllByTitle('Click to toggle % of invested capital');
    fireEvent.click(toggleCells[1]);

    expect(sessionStorage.getItem(METRIC_MODE_KEY)).toBe('ils');
  });
});
