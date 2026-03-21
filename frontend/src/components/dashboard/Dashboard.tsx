import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { fetchPortfolio } from '../../api/client';
import type { PortfolioResponse } from '../../api/client';
import SummaryCards from './SummaryCards';
import PortfolioChart from './PortfolioChart';
import AllocationDonut from './AllocationDonut';
import HoldingsTable from './HoldingsTable';
import { RefreshCw, AlertCircle } from 'lucide-react';

const Dashboard: React.FC = () => {
  const [data, setData] = useState<PortfolioResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadData = async (refresh = false) => {
    if (refresh) setRefreshing(true);
    else setLoading(true);
    
    try {
      const response = await fetchPortfolio(refresh);
      setData(response);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch portfolio:', err);
      // #region agent log
      {
        const ax = axios.isAxiosError(err)
          ? {
              status: err.response?.status,
              code: err.code,
              detail: err.response?.data,
            }
          : null;
        fetch('http://127.0.0.1:7777/ingest/1ce3031f-2bc0-48fe-922f-0cf284a32f33', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Debug-Session-Id': '6e21b2',
          },
          body: JSON.stringify({
            sessionId: '6e21b2',
            runId: 'pre-fix',
            hypothesisId: 'H1-H5',
            location: 'Dashboard.tsx:loadData',
            message: 'portfolio fetch failed',
            data: {
              errString: String(err),
              pageOrigin: typeof window !== 'undefined' ? window.location.origin : null,
              apiBase: import.meta.env.VITE_API_URL || 'http://localhost:8000',
              axios: ax,
            },
            timestamp: Date.now(),
          }),
        }).catch(() => {});
      }
      // #endregion
      setError('Failed to load portfolio data. Please ensure the backend is running.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  if (loading) {
    return (
      <div className="loading-state">
        <RefreshCw className="spin" size={48} />
        <p>Calculating Portfolio State...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-state card">
        <AlertCircle size={48} color="var(--pnl-down)" />
        <p>{error}</p>
        <button className="btn primary" onClick={() => loadData()}>Retry</button>
      </div>
    );
  }

  if (!data) return null;

  return (
    <div className="dashboard-view">
      <div className="dashboard-controls">
        <button 
          className={`btn-refresh ${refreshing ? 'loading' : ''}`} 
          onClick={() => loadData(true)}
          disabled={refreshing}
        >
          <RefreshCw size={16} className={refreshing ? 'spin' : ''} />
          <span>{refreshing ? 'Updating Prices...' : 'Refresh Prices'}</span>
        </button>
      </div>

      <SummaryCards summary={data.summary} />

      <PortfolioChart />

      <div className="dashboard-main-grid">
        <AllocationDonut positions={data.positions} />
        <HoldingsTable positions={data.positions} />
      </div>
    </div>
  );
};

export default Dashboard;
