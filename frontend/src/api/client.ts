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
  date: string;
  created_at: string;
}

export interface TransactionCreate {
  ticker: string;
  asset_name?: string;
  type: string;
  shares: number;
  price: number;
  currency?: string;
  fx_rate?: number;
  date: string;
}

export interface SymbolSearchResult {
  symbol: string;
  name: string;
  exchange: string;
}

export const searchSymbols = async (q: string, limit = 15): Promise<SymbolSearchResult[]> => {
  const response = await apiClient.get<SymbolSearchResult[]>('/api/market/search', {
    params: { q: q.trim(), limit },
  });
  return response.data;
};

// Helper to convert numeric strings to numbers
const toNum = (val: any): number => (val === null || val === undefined ? 0 : Number(val));

export const fetchPortfolio = async (refresh = false): Promise<PortfolioResponse> => {
  const response = await apiClient.get<any>(`/api/portfolio/?refresh=${refresh}`);
  const data = response.data;
  
  // Convert strings to numbers
  return {
    summary: {
      total_value_ils: toNum(data.summary.total_value_ils),
      unrealized_pnl_ils: toNum(data.summary.unrealized_pnl_ils),
      realized_pnl_ils: toNum(data.summary.realized_pnl_ils),
      total_pnl_ils: toNum(data.summary.total_pnl_ils),
      day_change_ils: toNum(data.summary.day_change_ils),
      day_change_pct: toNum(data.summary.day_change_pct),
      cash_balance_ils: toNum(data.summary.cash_balance_ils),
    },
    positions: data.positions.map((p: any) => ({
      ticker: p.ticker,
      shares: toNum(p.shares),
      average_cost: toNum(p.average_cost),
      current_price: toNum(p.current_price),
      market_value: toNum(p.market_value),
      unrealized_pnl: toNum(p.unrealized_pnl),
      day_change: toNum(p.day_change),
      split_adjusted: p.split_adjusted === true,
    })),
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
  const response = await apiClient.get<any[]>(`/api/transactions/?${params.toString()}`);
  return response.data.map((t: any) => ({
    ...t,
    shares: toNum(t.shares),
    price: toNum(t.price),
    fx_rate: toNum(t.fx_rate),
    ils_value: toNum(t.ils_value),
  }));
};

export const addTransaction = async (data: TransactionCreate): Promise<Transaction> => {
  const response = await apiClient.post<any>('/api/transactions/', data);
  const t = response.data;
  return {
    ...t,
    shares: toNum(t.shares),
    price: toNum(t.price),
    fx_rate: toNum(t.fx_rate),
    ils_value: toNum(t.ils_value),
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
  const response = await apiClient.get<any>(`/api/portfolio/history?${params.toString()}`);
  return {
    points: response.data.points.map((p: any) => ({
      date: p.date,
      total_value_ils: toNum(p.total_value_ils),
      total_pnl_ils: toNum(p.total_pnl_ils),
    })),
    pct_baseline_date: response.data.pct_baseline_date ?? null,
  };
};

export default apiClient;
