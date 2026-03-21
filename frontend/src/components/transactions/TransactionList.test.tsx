import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import TransactionList from './TransactionList';
import * as api from '../../api/client';

vi.mock('../../api/client', () => ({
  fetchTransactions: vi.fn().mockResolvedValue([]),
  deleteTransaction: vi.fn(),
  deleteAllTransactions: vi.fn(),
}));

describe('TransactionList', () => {
  beforeEach(() => {
    vi.mocked(api.fetchTransactions).mockClear();
    vi.mocked(api.fetchTransactions).mockResolvedValue([]);
  });

  it('loads raw view by default then refetches with adjusted when Split-adjusted is chosen', async () => {
    render(<TransactionList />);

    await waitFor(() => {
      expect(api.fetchTransactions).toHaveBeenCalledWith(0, 500, 'raw');
    });

    fireEvent.click(screen.getByRole('button', { name: 'Split-adjusted' }));

    await waitFor(() => {
      expect(api.fetchTransactions).toHaveBeenCalledWith(0, 500, 'adjusted');
    });
  });

  it('shows Transaction History heading and no transaction ID column (UI-09)', async () => {
    vi.mocked(api.fetchTransactions).mockResolvedValue([
      {
        id: 99,
        ticker: 'AAPL',
        asset_name: 'Apple',
        type: 'BUY',
        shares: 1,
        price: 100,
        currency: 'USD',
        fx_rate: 3.5,
        ils_value: 350,
        date: '2024-01-01',
        created_at: '2024-01-01T00:00:00',
      },
    ] as any);

    render(<TransactionList />);

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: 'Transaction History' })).toBeInTheDocument();
    });

    const headers = screen.getAllByRole('columnheader');
    expect(headers.some((th) => /\bid\b/i.test(th.textContent || ''))).toBe(false);
  });
});
