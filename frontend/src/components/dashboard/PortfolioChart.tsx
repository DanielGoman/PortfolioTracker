import React, { useState, useEffect, useMemo } from 'react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts';
import { fetchPortfolioHistory } from '../../api/client';
import type { HistoryPoint } from '../../api/client';
import { formatIls } from '../../utils/currencyFormat';

const ranges = ['1M', '3M', 'YTD', '1Y', 'ALL'];

/** Once per browser tab session: rebuild persisted history (fixes stale rows after valuation logic changes). */
const HISTORY_RECALC_SESSION_KEY = 'pt_portfolio_history_recalc_v2';

export type PortfolioChartProps = { historyReloadKey?: number };

export const PortfolioChart: React.FC<PortfolioChartProps> = ({
  historyReloadKey = 0,
}) => {
  const [data, setData] = useState<HistoryPoint[]>([]);
  const [pctBaselineDate, setPctBaselineDate] = useState<string | null>(null);
  const [range, setRange] = useState('1M');
  const [viewMode, setViewMode] = useState<'ILS' | '%' | 'PnL'>('ILS');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      try {
        const parentTriggeredReload = historyReloadKey > 0;
        let rebuild = false;
        if (!parentTriggeredReload && typeof sessionStorage !== 'undefined') {
          if (sessionStorage.getItem(HISTORY_RECALC_SESSION_KEY) !== '1') {
            rebuild = true;
            sessionStorage.setItem(HISTORY_RECALC_SESSION_KEY, '1');
          }
        }
        const result = await fetchPortfolioHistory(range, rebuild);
        setData(result.points || []);
        setPctBaselineDate(result.pct_baseline_date ?? null);
      } catch (error) {
        console.error('Failed to fetch history:', error);
        if (typeof sessionStorage !== 'undefined') {
          sessionStorage.removeItem(HISTORY_RECALC_SESSION_KEY);
        }
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, [range, historyReloadKey]);

  const processedData = useMemo(() => {
    if (!data || data.length === 0) return [];

    // Skip pre-investment days (cash-only); chart starts at first BUY date.
    const invested =
      pctBaselineDate != null
        ? data.filter((p) => p.date >= pctBaselineDate)
        : [...data];

    if (invested.length === 0) return [];

    const baselineNav = invested[0].total_value_ils;

    let filtered = [...invested];

    // Weekly aggregation for 1Y/ALL to improve performance/smoothness
    if (range === '1Y' || range === 'ALL') {
      const weekly: HistoryPoint[] = [];
      filtered.forEach((point, index) => {
        if (index === 0 || index === filtered.length - 1 || index % 7 === 0) {
          weekly.push(point);
        }
      });
      filtered = weekly;
    }

    const startValueForPct =
      baselineNav > 0 ? baselineNav : filtered[0]?.total_value_ils ?? 0;

    return filtered.map((point) => ({
      ...point,
      displayValue:
        viewMode === 'ILS'
          ? point.total_value_ils
          : viewMode === 'PnL'
            ? point.total_pnl_ils
            : startValueForPct === 0
              ? 0
              : ((point.total_value_ils / startValueForPct) - 1) * 100,
    }));
  }, [data, range, viewMode, pctBaselineDate]);

  const formatYAxis = (value: number) => {
    if (viewMode === 'ILS' || viewMode === 'PnL') {
      const abs = Math.abs(value);
      if (abs >= 1000) return `ILS ${(value / 1000).toFixed(0)}k`;
      return `ILS ${value.toFixed(0)}`;
    }
    return `${value.toFixed(1)}%`;
  };

  const formatXAxis = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString('en-GB', { month: 'short' });
  };

  // Custom function to only show a tick if the month changes
  const getCustomTicks = (dataList: typeof processedData) => {
    const ticks: string[] = [];
    let currentMonth = '';
    
    dataList.forEach((point) => {
      const pointMonth = new Date(point.date).toLocaleDateString('en-GB', { month: 'short', year: 'numeric' });
      if (pointMonth !== currentMonth) {
        ticks.push(point.date);
        currentMonth = pointMonth;
      }
    });
    
    return ticks;
  };

  const customTicks = useMemo(() => getCustomTicks(processedData), [processedData]);

  return (
    <div className="card portfolio-chart-card">
      <div className="chart-header">
        <div className="chart-toggles">
          <div className="range-selector">
            {ranges.map((r) => (
              <button
                key={r}
                className={`range-btn ${range === r ? 'active' : ''}`}
                onClick={() => setRange(r)}
              >
                {r}
              </button>
            ))}
          </div>
          <div className="view-mode-toggle">
            <button
              className={`toggle-btn ${viewMode === 'ILS' ? 'active' : ''}`}
              onClick={() => setViewMode('ILS')}
            >
              ILS
            </button>
            <button
              className={`toggle-btn ${viewMode === '%' ? 'active' : ''}`}
              onClick={() => setViewMode('%')}
            >
              %
            </button>
            <button
              className={`toggle-btn ${viewMode === 'PnL' ? 'active' : ''}`}
              onClick={() => setViewMode('PnL')}
            >
              P&amp;L
            </button>
          </div>
        </div>
      </div>

      <div className="chart-wrapper" style={{ height: '300px', width: '100%' }}>
        {loading && data.length === 0 ? (
          <div className="chart-loading">Loading historical data...</div>
        ) : data.length === 0 ? (
          <div className="chart-loading">No historical data available.</div>
        ) : processedData.length === 0 ? (
          <div className="chart-loading">No invested history in this range.</div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={processedData} style={{ outline: 'none' }}>
              <defs>
                <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#00ffc2" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#00ffc2" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#2d2d2d" vertical={false} />
              {viewMode === 'PnL' && (
                <ReferenceLine y={0} stroke="#666" strokeDasharray="4 4" />
              )}
              <XAxis
                dataKey="date"
                stroke="#888"
                fontSize={12}
                tickLine={false}
                axisLine={false}
                ticks={customTicks}
                tickFormatter={formatXAxis}
              />
              <YAxis
                stroke="#888"
                fontSize={12}
                tickLine={false}
                axisLine={false}
                tickFormatter={formatYAxis}
                domain={['auto', 'auto']}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1a1a1a',
                  border: '1px solid #333',
                  borderRadius: '8px',
                  color: '#fff',
                }}
                itemStyle={{ color: '#00ffc2' }}
                labelFormatter={(label) => {
                  if (label) {
                    const date = new Date(label);
                    if (!isNaN(date.getTime())) {
                      return date.toLocaleDateString('en-GB', {
                        day: '2-digit',
                        month: 'short',
                        year: 'numeric'
                      });
                    }
                  }
                  return label;
                }}
                formatter={(value: any) => [
                  viewMode === '%'
                    ? `${Number(value).toFixed(2)}%`
                    : formatIls(Number(value), { maximumFractionDigits: 0 }),
                  viewMode === 'ILS'
                    ? 'Value'
                    : viewMode === 'PnL'
                      ? 'P&L'
                      : 'Growth',
                ]}
                labelStyle={{ color: '#888', marginBottom: '4px' }}
              />
              <Area
                type="monotone"
                dataKey="displayValue"
                stroke="#00ffc2"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#colorValue)"
                animationDuration={1000}
                style={{ outline: 'none' }}
              />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
};

export default PortfolioChart;
