import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { PortfolioChart, formatChartXAxisDate } from './PortfolioChart';
import * as api from '../../api/client';

// Mock ResizeObserver which is not available in JSDOM
vi.stubGlobal('ResizeObserver', vi.fn().mockImplementation(() => ({
  observe: vi.fn(),
  unobserve: vi.fn(),
  disconnect: vi.fn(),
})));


vi.mock('../../api/client', async () => {
  const actual = await vi.importActual('../../api/client');
  return {
    ...actual,
    fetchPortfolioHistory: vi.fn(),
  };
});

// Mock ResponsiveContainer to render children directly in tests
vi.mock('recharts', async () => {
  const actual = await vi.importActual('recharts');
  return {
    ...actual,
    ResponsiveContainer: ({ children }: any) => (
      <div style={{ width: '800px', height: '400px' }}>{children}</div>
    ),
  };
});

const mockHistoryData = {
  points: [
    { date: '2023-01-01', total_value_ils: 10000, total_pnl_ils: 0 },
    { date: '2023-01-02', total_value_ils: 10500, total_pnl_ils: 200 },
    { date: '2023-01-03', total_value_ils: 11000, total_pnl_ils: 500 },
  ],
};

describe('formatChartXAxisDate (UI-08)', () => {
  it('formats ISO date as en-US month short + year', () => {
    const label = formatChartXAxisDate('2024-01-15');
    expect(label).toContain('Jan');
    expect(label).toContain('2024');
  });
});

describe('PortfolioChart', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    sessionStorage.clear();
    (api.fetchPortfolioHistory as any).mockResolvedValue(mockHistoryData);
  });

  it('renders loading state initially', async () => {
    render(<PortfolioChart />);
    expect(screen.getByText(/loading historical data/i)).toBeInTheDocument();
  });

  it('renders chart after data is loaded', async () => {
    render(<PortfolioChart />);
    await waitFor(() => {
      expect(screen.queryByText(/loading historical data/i)).not.toBeInTheDocument();
    });
    // Range buttons should be present
    expect(screen.getByText('1M')).toBeInTheDocument();
    expect(screen.getByText('3M')).toBeInTheDocument();
    expect(screen.getByText('1Y')).toBeInTheDocument();
    expect(screen.getByText('ALL')).toBeInTheDocument();
  });

  it('changes range when range button is clicked', async () => {
    render(<PortfolioChart />);
    await waitFor(() => expect(api.fetchPortfolioHistory).toHaveBeenCalled());

    const threeMonthBtn = screen.getByText('3M');
    fireEvent.click(threeMonthBtn);

    await waitFor(() => {
      expect(api.fetchPortfolioHistory).toHaveBeenCalledWith('3M', false);
    });
  });

  it('toggles view mode between ₪, %, and P&L', async () => {
    render(<PortfolioChart />);
    await waitFor(() => expect(api.fetchPortfolioHistory).toHaveBeenCalled());

    const ilsBtn = screen.getByRole('button', { name: '₪' });
    const pctBtn = screen.getByText('%');
    const pnlBtn = screen.getByRole('button', { name: /P&L/i });

    expect(ilsBtn).toHaveClass('active');
    expect(pctBtn).not.toHaveClass('active');
    expect(pnlBtn).not.toHaveClass('active');

    fireEvent.click(pctBtn);
    expect(pctBtn).toHaveClass('active');
    expect(ilsBtn).not.toHaveClass('active');

    fireEvent.click(pnlBtn);
    expect(pnlBtn).toHaveClass('active');
    expect(pctBtn).not.toHaveClass('active');
  });
});
