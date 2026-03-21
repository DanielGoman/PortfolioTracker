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
});
