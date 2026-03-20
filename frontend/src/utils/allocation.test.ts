import { describe, it, expect } from 'vitest';
import { transformHoldings } from './allocation';
import type { Position } from '../api/client';

describe('Allocation Utility', () => {
  const mockPositions: Partial<Position>[] = [
    { ticker: 'AAPL', market_value: 1000 },
    { ticker: 'MSFT', market_value: 900 },
    { ticker: 'GOOGL', market_value: 800 },
    { ticker: 'AMZN', market_value: 700 },
    { ticker: 'TSLA', market_value: 600 },
    { ticker: 'META', market_value: 500 },
    { ticker: 'NVDA', market_value: 400 },
    { ticker: 'NFLX', market_value: 300 },
    { ticker: 'ADBE', market_value: 200 },
    { ticker: 'CRM', market_value: 100 },
    { ticker: 'AMD', market_value: 50 },
    { ticker: 'INTC', market_value: 40 },
  ];

  it('should sort positions by market value descending', () => {
    const data = [{ ticker: 'B', market_value: 10 }, { ticker: 'A', market_value: 20 }];
    const result = transformHoldings(data as Position[]);
    expect(result[0].name).toBe('A');
    expect(result[1].name).toBe('B');
  });

  it('should take the top 10 positions as individual entries', () => {
    const result = transformHoldings(mockPositions as Position[]);
    expect(result.length).toBe(11); // 10 individual + 1 "Other"
    expect(result[0].name).toBe('AAPL');
    expect(result[9].name).toBe('CRM');
  });

  it('should group positions beyond top 10 into "Other"', () => {
    const result = transformHoldings(mockPositions as Position[]);
    const other = result.find(r => r.name === 'Other');
    expect(other).toBeDefined();
    expect(other?.value).toBe(90); // 50 (AMD) + 40 (INTC)
  });

  it('should return only 10 entries if there are exactly 10 positions', () => {
    const exactly10 = mockPositions.slice(0, 10);
    const result = transformHoldings(exactly10 as Position[]);
    expect(result.length).toBe(10);
    expect(result.find(r => r.name === 'Other')).toBeUndefined();
  });

  it('should handle empty positions list', () => {
    const result = transformHoldings([]);
    expect(result).toEqual([]);
  });
});
