import { describe, it, expect, vi, beforeEach } from 'vitest';
import apiClient, { fetchPortfolio } from './client';

vi.mock('axios', () => {
  const mockAxiosInstance = {
    get: vi.fn(),
    post: vi.fn(),
    delete: vi.fn(),
    defaults: { headers: {} },
    interceptors: { request: { use: vi.fn() }, response: { use: vi.fn() } },
  };
  return {
    default: {
      create: vi.fn(() => mockAxiosInstance),
    },
  };
});

describe('API Client', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('fetchPortfolio should call the correct endpoint', async () => {
    const mockData = {
      summary: {
        invested_capital_ils: 0,
        total_deposits_ils: 0,
        total_withdrawals_ils: 0,
      },
      positions: [],
    };
    vi.mocked(apiClient.get).mockResolvedValue({ data: mockData });

    const result = await fetchPortfolio();
    expect(apiClient.get).toHaveBeenCalledWith('/api/portfolio/?refresh=false');
    expect(result.positions).toEqual([]);
    expect(result.summary.total_value_ils).toBe(0);
    expect(result.summary.cash_balance_ils).toBe(0);
  });
});
