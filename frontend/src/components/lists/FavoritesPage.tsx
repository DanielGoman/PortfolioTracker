import React, { useCallback, useEffect, useState } from 'react';
import { RefreshCw, Trash2, Star } from 'lucide-react';
import { fetchFavorites, removeFavorite } from '../../api/client';
import type { ListedTicker } from '../../api/client';
import { formatIlsParts } from '../../utils/currencyFormat';
import { CurrencyPartsText } from '../shared/CurrencyPartsText';

const FavoritesPage: React.FC = () => {
  const [items, setItems] = useState<ListedTicker[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async (refresh = false) => {
    if (refresh) setRefreshing(true);
    else setLoading(true);
    try {
      const data = await fetchFavorites(refresh);
      setItems(data);
      setError(null);
    } catch (e) {
      console.error(e);
      setError('Could not load favorites.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    void load(false);
  }, [load]);

  const handleRemove = async (ticker: string) => {
    try {
      await removeFavorite(ticker);
      setItems((prev) => prev.filter((x) => x.ticker !== ticker));
    } catch (e) {
      console.error(e);
      alert('Failed to remove favorite.');
    }
  };

  if (loading) {
    return (
      <div className="loading-state">
        <RefreshCw className="spin" size={48} />
        <p>Loading favorites…</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-state card">
        <p>{error}</p>
        <button type="button" className="btn primary" onClick={() => void load(false)}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="list-page">
      <div className="list-page-toolbar">
        <h2 className="list-page-title">
          <Star size={22} className="list-page-title-icon" aria-hidden />
          Favorites
        </h2>
        <button
          type="button"
          className={`btn-refresh ${refreshing ? 'loading' : ''}`}
          onClick={() => void load(true)}
          disabled={refreshing}
        >
          <RefreshCw size={16} className={refreshing ? 'spin' : ''} />
          <span>{refreshing ? 'Refreshing…' : 'Refresh prices'}</span>
        </button>
      </div>

      <div className="card table-card list-page-card">
        {items.length === 0 ? (
          <p className="empty-state padded">No favorites yet. Add stars from the holdings table.</p>
        ) : (
          <div className="table-wrapper">
            <table className="holdings-table">
              <thead>
                <tr>
                  <th>Ticker</th>
                  <th>Name</th>
                  <th>Price (₪)</th>
                  <th>Day change (₪)</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map((row) => (
                  <tr key={row.ticker}>
                    <td className="ticker">{row.ticker}</td>
                    <td>{row.name}</td>
                    <td>
                      <CurrencyPartsText parts={formatIlsParts(row.current_price)} />
                    </td>
                    <td className={row.day_change >= 0 ? 'up' : 'down'}>
                      <CurrencyPartsText parts={formatIlsParts(row.day_change)} />
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn icon-btn danger-ghost"
                        title="Remove from favorites"
                        onClick={() => void handleRemove(row.ticker)}
                      >
                        <Trash2 size={18} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default FavoritesPage;
