import React, { useEffect, useState } from 'react';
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
  const [historyReloadKey, setHistoryReloadKey] = useState(0);

  const loadData = async (refresh = false) => {
    if (refresh) setRefreshing(true);
    else setLoading(true);
    
    try {
      const response = await fetchPortfolio(refresh);
      setData(response);
      if (refresh) setHistoryReloadKey((k) => k + 1);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch portfolio:', err);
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

      <SummaryCards summary={data.summary} positions={data.positions} />

      {data.warnings && data.warnings.length > 0 ? (
        <div className="portfolio-warnings card" role="status">
          <AlertCircle size={20} aria-hidden />
          <ul>
            {data.warnings.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        </div>
      ) : null}

      <PortfolioChart historyReloadKey={historyReloadKey} />

      <div className="dashboard-main-grid">
        <AllocationDonut positions={data.positions} />
        <HoldingsTable positions={data.positions} summary={data.summary} />
      </div>
    </div>
  );
};

export default Dashboard;
