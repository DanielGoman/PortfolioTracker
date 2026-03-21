import axios from 'axios';

/** In dev, default to same-origin so Vite proxies `/api` → backend (no CORS). */
const envUrl = import.meta.env.VITE_API_URL as string | undefined;
const VITE_API_URL =
  envUrl !== undefined && envUrl !== ''
    ? envUrl
    : import.meta.env.DEV
      ? ''
      : 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: VITE_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface PortfolioSummary {
  total_value_ils: number;
  unrealized_pnl_ils: number;
  realized_pnl_ils: number;
  total_pnl_ils: number;
  day_change_ils: number;
  day_change_pct: number;
  cash_balance_ils: number;
  /** Net deposits minus withdrawals (ILS). */
  invested_capital_ils: number;
  total_deposits_ils: number;
  total_withdrawals_ils: number;
}

export interface StockDetail {
  ticker: string;
  name: string;
  exchange: string;
  industry: string;
  sector: string;
  country: string;
  quote_currency: string;
  current_price: number | null;
  previous_close: number | null;
  day_change: number | null;
  day_change_pct: number | null;
  market_cap: number | null;
  week_52_high: number | null;
  week_52_low: number | null;
  description: string;
  is_favorite: boolean;
  on_watchlist: boolean;
}

export interface Position {
  ticker: string;
  shares: number;
  average_cost: number;
  current_price: number;
  market_value: number;
  unrealized_pnl: number;
  day_change: number;
  /** True when share counts are split-adjusted (equity rows from API). */
  split_adjusted?: boolean;
  is_favorite?: boolean;
  on_watchlist?: boolean;
}

export interface PortfolioResponse {
  summary: PortfolioSummary;
  positions: Position[];
  warnings?: string[];
}

export interface HistoryPoint {
  date: string;
  total_value_ils: number;
  /** Realized + unrealized P&L vs average cost (matches portfolio summary). */
  total_pnl_ils: number;
}

export interface HistoryResponse {
  points: HistoryPoint[];
  /** First BUY date; % mode uses first NAV on/after this (skips pre-investment cash). */
  pct_baseline_date?: string | null;
}

export interface Transaction {
  id: number;
  ticker: string;
  asset_name: string;
  type: 'BUY' | 'SELL' | 'DEPOSIT' | 'WITHDRAW' | 'DIVIDEND' | 'INTEREST';
  shares: number;
  price: number;
  currency: string;
  fx_rate: number;
  ils_value: number;
  commission?: number | null;
  tax?: number | null;
  date: string;
  created_at: string;
}

export interface TransactionCreate {
  ticker?: string;
  asset_name?: string;
  type: string;
  shares: number;
  price: number;
  currency?: string;
  fx_rate?: number;
  date: string;
  commission?: number | null;
  tax?: number | null;
}

export interface SymbolSearchResult {
  symbol: string;
  name: string;
  exchange: string;
}

export interface AppSettings {
  default_sell_tax_rate: number;
}

export interface ListedTicker {
  ticker: string;
  name: string;
  currency: string;
  current_price: number;
  day_change: number;
  yesterday_close: number;
}

export const searchSymbols = async (q: string, limit = 15): Promise<SymbolSearchResult[]> => {
  const response = await apiClient.get<SymbolSearchResult[]>('/api/search', {
    params: { q: q.trim(), limit },
  });
  return response.data;
};

export const fetchQuoteCurrency = async (ticker: string): Promise<string> => {
  const response = await apiClient.get<{ ticker: string; currency: string }>(
    '/api/market/quote-currency',
    { params: { ticker: ticker.trim() } },
  );
  return (response.data.currency || 'USD').toUpperCase();
};

export const fetchSettings = async (): Promise<AppSettings> => {
  const response = await apiClient.get<AppSettings>('/api/settings/');
  return {
    default_sell_tax_rate: Number(response.data.default_sell_tax_rate ?? 0),
  };
};

export const updateSettings = async (partial: Partial<AppSettings>): Promise<AppSettings> => {
  const response = await apiClient.post<AppSettings>('/api/settings/', partial);
  return {
    default_sell_tax_rate: Number(response.data.default_sell_tax_rate ?? 0),
  };
};

export const fetchFavorites = async (refresh = false): Promise<ListedTicker[]> => {
  const response = await apiClient.get<{ items: ListedTicker[] }>('/api/lists/favorites', {
    params: refresh ? { refresh: true } : {},
  });
  return response.data.items ?? [];
};

export const addFavorite = async (ticker: string): Promise<void> => {
  await apiClient.post(`/api/lists/favorites/${encodeURIComponent(ticker.trim())}`);
};

export const removeFavorite = async (ticker: string): Promise<void> => {
  await apiClient.delete(`/api/lists/favorites/${encodeURIComponent(ticker.trim())}`);
};

export const fetchWatchlistItems = async (refresh = false): Promise<ListedTicker[]> => {
  const response = await apiClient.get<{ items: ListedTicker[] }>('/api/lists/watchlist', {
    params: refresh ? { refresh: true } : {},
  });
  return response.data.items ?? [];
};

export const addWatchlist = async (ticker: string): Promise<void> => {
  await apiClient.post(`/api/lists/watchlist/${encodeURIComponent(ticker.trim())}`);
};

export const removeWatchlist = async (ticker: string): Promise<void> => {
  await apiClient.delete(`/api/lists/watchlist/${encodeURIComponent(ticker.trim())}`);
};

// Helper to convert numeric strings to numbers
const toNum = (val: unknown): number => (val === null || val === undefined ? 0 : Number(val));

export const fetchStockDetail = async (ticker: string): Promise<StockDetail> => {
  const response = await apiClient.get<Record<string, unknown>>(
    `/api/stock/${encodeURIComponent(ticker.trim())}`,
  );
  const d = response.data;
  return {
    ticker: String(d.ticker ?? ''),
    name: String(d.name ?? ''),
    exchange: String(d.exchange ?? ''),
    industry: String(d.industry ?? ''),
    sector: String(d.sector ?? ''),
    country: String(d.country ?? ''),
    quote_currency: String(d.quote_currency ?? ''),
    current_price: d.current_price == null ? null : toNum(d.current_price),
    previous_close: d.previous_close == null ? null : toNum(d.previous_close),
    day_change: d.day_change == null ? null : toNum(d.day_change),
    day_change_pct: d.day_change_pct == null ? null : toNum(d.day_change_pct),
    market_cap: d.market_cap == null ? null : toNum(d.market_cap),
    week_52_high: d.week_52_high == null ? null : toNum(d.week_52_high),
    week_52_low: d.week_52_low == null ? null : toNum(d.week_52_low),
    description: String(d.description ?? ''),
    is_favorite: d.is_favorite === true,
    on_watchlist: d.on_watchlist === true,
  };
};

export const fetchPortfolio = async (refresh = false): Promise<PortfolioResponse> => {
  const response = await apiClient.get<Record<string, unknown>>(`/api/portfolio/?refresh=${refresh}`);
  const data = response.data;

  // Convert strings to numbers
  return {
    summary: {
      total_value_ils: toNum((data.summary as Record<string, unknown>)?.total_value_ils),
      unrealized_pnl_ils: toNum((data.summary as Record<string, unknown>)?.unrealized_pnl_ils),
      realized_pnl_ils: toNum((data.summary as Record<string, unknown>)?.realized_pnl_ils),
      total_pnl_ils: toNum((data.summary as Record<string, unknown>)?.total_pnl_ils),
      day_change_ils: toNum((data.summary as Record<string, unknown>)?.day_change_ils),
      day_change_pct: toNum((data.summary as Record<string, unknown>)?.day_change_pct),
      cash_balance_ils: toNum((data.summary as Record<string, unknown>)?.cash_balance_ils),
      invested_capital_ils: toNum((data.summary as Record<string, unknown>)?.invested_capital_ils),
      total_deposits_ils: toNum((data.summary as Record<string, unknown>)?.total_deposits_ils),
      total_withdrawals_ils: toNum((data.summary as Record<string, unknown>)?.total_withdrawals_ils),
    },
    positions: ((data.positions as unknown[]) ?? []).map((p) => {
      const row = p as Record<string, unknown>;
      return {
        ticker: String(row.ticker),
        shares: toNum(row.shares),
        average_cost: toNum(row.average_cost),
        current_price: toNum(row.current_price),
        market_value: toNum(row.market_value),
        unrealized_pnl: toNum(row.unrealized_pnl),
        day_change: toNum(row.day_change),
        split_adjusted: row.split_adjusted === true,
        is_favorite: row.is_favorite === true,
        on_watchlist: row.on_watchlist === true,
      };
    }),
    warnings: Array.isArray(data.warnings) ? data.warnings.map(String) : [],
  };
};

export type TransactionViewMode = 'raw' | 'adjusted';

export const fetchTransactions = async (
  skip = 0,
  limit = 100,
  view: TransactionViewMode = 'raw',
): Promise<Transaction[]> => {
  const params = new URLSearchParams({
    skip: String(skip),
    limit: String(limit),
  });
  if (view === 'adjusted') params.set('view', 'adjusted');
  const response = await apiClient.get<unknown[]>(`/api/transactions/?${params.toString()}`);
  return response.data.map((raw) => {
    const t = raw as Record<string, unknown>;
    return {
      ...t,
      shares: toNum(t.shares),
      price: toNum(t.price),
      fx_rate: toNum(t.fx_rate),
      ils_value: toNum(t.ils_value),
      commission: t.commission == null ? null : toNum(t.commission),
      tax: t.tax == null ? null : toNum(t.tax),
    } as Transaction;
  });
};

export const addTransaction = async (data: TransactionCreate): Promise<Transaction> => {
  const response = await apiClient.post<Record<string, unknown>>('/api/transactions/', data);
  const t = response.data as Record<string, unknown>;
  return {
    ...(t as unknown as Transaction),
    shares: toNum(t.shares),
    price: toNum(t.price),
    fx_rate: toNum(t.fx_rate),
    ils_value: toNum(t.ils_value),
    commission: t.commission == null ? null : toNum(t.commission),
    tax: t.tax == null ? null : toNum(t.tax),
  };
};

export const deleteTransaction = async (id: number): Promise<{ status: string; id: number }> => {
  const response = await apiClient.delete<{ status: string; id: number }>(`/api/transactions/${id}`);
  return response.data;
};

export const deleteAllTransactions = async (): Promise<{ status: string; deleted: number }> => {
  const response = await apiClient.delete<{ status: string; deleted: number }>('/api/transactions/all');
  return response.data;
};

export const fetchPortfolioHistory = async (
  range: string = '1M',
  rebuild = false,
): Promise<HistoryResponse> => {
  const params = new URLSearchParams({ range });
  if (rebuild) params.set('rebuild', 'true');
  const response = await apiClient.get<Record<string, unknown>>(`/api/portfolio/history?${params.toString()}`);
  return {
    points: ((response.data.points as unknown[]) ?? []).map((p) => {
      const row = p as Record<string, unknown>;
      return {
        date: String(row.date),
        total_value_ils: toNum(row.total_value_ils),
        total_pnl_ils: toNum(row.total_pnl_ils),
      };
    }),
    pct_baseline_date: (response.data.pct_baseline_date as string | null | undefined) ?? null,
  };
};

export default apiClient;
