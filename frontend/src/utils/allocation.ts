import type { Position } from '../api/client';

export interface AllocationEntry {
  name: string;
  value: number;
}

/**
 * Transforms positions into an array suitable for Recharts Donut chart.
 * Sorts by market value descending, takes top 10, and groups the rest as "Other".
 */
export const transformHoldings = (positions: Position[]): AllocationEntry[] => {
  if (!positions || positions.length === 0) {
    return [];
  }

  // Sort by market value descending
  const sorted = [...positions].sort((a, b) => b.market_value - a.market_value);

  if (sorted.length <= 10) {
    return sorted.map(p => ({
      name: p.ticker,
      value: p.market_value
    }));
  }

  // Take top 10
  const top10 = sorted.slice(0, 10).map(p => ({
    name: p.ticker,
    value: p.market_value
  }));

  // Group the rest
  const others = sorted.slice(10);
  const othersValue = others.reduce((sum, p) => sum + p.market_value, 0);

  return [
    ...top10,
    { name: 'Other', value: othersValue }
  ];
};
