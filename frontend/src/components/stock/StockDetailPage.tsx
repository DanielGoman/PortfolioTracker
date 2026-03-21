import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import {
  fetchStockDetail,
  addFavorite,
  removeFavorite,
  addWatchlist,
  removeWatchlist,
} from '../../api/client';
import type { StockDetail } from '../../api/client';
import { formatInTransactionCurrencyParts } from '../../utils/currencyFormat';
import { CurrencyPartsText } from '../shared/CurrencyPartsText';
import { ArrowLeft, Star, Bookmark } from 'lucide-react';

function formatBigNumber(n: number, currencyCode: string): string {
  if (!Number.isFinite(n)) return '—';
  const c = (currencyCode || 'USD').toUpperCase();
  try {
    if (c === 'USD' || c === 'EUR' || c === 'GBP' || c === 'ILS') {
      return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: c === 'ILS' ? 'ILS' : c,
        notation: 'compact',
        maximumFractionDigits: 2,
      }).format(n);
    }
  } catch {
    /* fall through */
  }
  return `${c} ${n.toLocaleString('en-US', { maximumFractionDigits: 0 })}`;
}

const StockDetailPage: React.FC = () => {
  const { ticker } = useParams<{ ticker: string }>();
  const navigate = useNavigate();
  const [data, setData] = useState<StockDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const sym = decodeURIComponent(ticker || '').trim().toUpperCase();

  const load = useCallback(async () => {
    if (!sym) {
      setError('Missing ticker');
      setLoading(false);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const d = await fetchStockDetail(sym);
      setData(d);
    } catch (e) {
      console.error(e);
      setError('Could not load stock details.');
      setData(null);
    } finally {
      setLoading(false);
    }
  }, [sym]);

  useEffect(() => {
    void load();
  }, [load]);

  const toggleFav = async () => {
    if (!data) return;
    setBusy(true);
    try {
      if (data.is_favorite) await removeFavorite(data.ticker);
      else await addFavorite(data.ticker);
      setData((prev) => (prev ? { ...prev, is_favorite: !prev.is_favorite } : prev));
    } catch (err) {
      console.error(err);
    } finally {
      setBusy(false);
    }
  };

  const toggleWl = async () => {
    if (!data) return;
    setBusy(true);
    try {
      if (data.on_watchlist) await removeWatchlist(data.ticker);
      else await addWatchlist(data.ticker);
      setData((prev) => (prev ? { ...prev, on_watchlist: !prev.on_watchlist } : prev));
    } catch (err) {
      console.error(err);
    } finally {
      setBusy(false);
    }
  };

  const ccy = data?.quote_currency || 'USD';

  if (loading) {
    return (
      <div className="stock-detail-page">
        <p className="muted">Loading…</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="stock-detail-page">
        <button type="button" className="btn link-back" onClick={() => navigate(-1)}>
          <ArrowLeft size={18} /> Back
        </button>
        <p className="form-error">{error || 'Not found'}</p>
      </div>
    );
  }

  const priceParts =
    data.current_price != null
      ? formatInTransactionCurrencyParts(data.current_price, ccy === 'ILS' ? 'ILA' : ccy)
      : null;
  const chg = data.day_change;
  const chgPct = data.day_change_pct;
  const chgParts =
    chg != null
      ? formatInTransactionCurrencyParts(Math.abs(chg), ccy === 'ILS' ? 'ILA' : ccy)
      : null;
  const pctStr = chgPct != null ? ` (${chgPct >= 0 ? '+' : ''}${chgPct.toFixed(2)}%)` : '';

  return (
    <div className="stock-detail-page">
      <button type="button" className="btn link-back" onClick={() => navigate(-1)}>
        <ArrowLeft size={18} /> Back
      </button>

      <header className="stock-detail-header">
        <div>
          <h2 className="stock-detail-name">{data.name || data.ticker}</h2>
          <p className="stock-detail-meta">
            <strong>{data.ticker}</strong>
            {data.exchange ? ` · ${data.exchange}` : ''}
          </p>
        </div>
        <div className="stock-detail-actions">
          <button
            type="button"
            className={`btn secondary ${data.is_favorite ? 'active' : ''}`}
            disabled={busy}
            onClick={() => void toggleFav()}
          >
            <Star size={18} fill={data.is_favorite ? 'currentColor' : 'none'} />
            {data.is_favorite ? 'Favorited' : 'Add to favorites'}
          </button>
          <button
            type="button"
            className={`btn secondary ${data.on_watchlist ? 'active' : ''}`}
            disabled={busy}
            onClick={() => void toggleWl()}
          >
            <Bookmark size={18} fill={data.on_watchlist ? 'currentColor' : 'none'} />
            {data.on_watchlist ? 'On watchlist' : 'Add to watchlist'}
          </button>
        </div>
      </header>

      <div className="stock-detail-grid card">
        <section>
          <h3 className="stock-detail-section-title">Profile</h3>
          <dl className="stock-detail-dl">
            <dt>Industry</dt>
            <dd>{data.industry || '—'}</dd>
            <dt>Sector</dt>
            <dd>{data.sector || '—'}</dd>
            <dt>Country</dt>
            <dd>{data.country || '—'}</dd>
          </dl>
        </section>
        <section>
          <h3 className="stock-detail-section-title">Quote</h3>
          <dl className="stock-detail-dl">
            <dt>Price</dt>
            <dd className={chg != null && chg < 0 ? 'down' : chg != null && chg > 0 ? 'up' : ''}>
              {priceParts ? <CurrencyPartsText parts={priceParts} /> : '—'}
              {chg != null && chgParts ? (
                <>
                  {' '}
                  {chg >= 0 ? '+' : '−'}
                  <CurrencyPartsText parts={chgParts} />
                  {pctStr}
                </>
              ) : null}
            </dd>
            <dt>52-week range</dt>
            <dd>
              {data.week_52_low != null && data.week_52_high != null ? (
                <>
                  <CurrencyPartsText
                    parts={formatInTransactionCurrencyParts(
                      data.week_52_low,
                      ccy === 'ILS' ? 'ILA' : ccy,
                    )}
                  />{' '}
                  –{' '}
                  <CurrencyPartsText
                    parts={formatInTransactionCurrencyParts(
                      data.week_52_high,
                      ccy === 'ILS' ? 'ILA' : ccy,
                    )}
                  />
                </>
              ) : (
                '—'
              )}
            </dd>
            <dt>Market cap</dt>
            <dd>{data.market_cap != null ? formatBigNumber(data.market_cap, ccy) : '—'}</dd>
          </dl>
        </section>
      </div>

      {data.description ? (
        <div className="card stock-detail-about">
          <h3 className="stock-detail-section-title">About</h3>
          <p className="stock-detail-desc">{data.description}</p>
        </div>
      ) : null}
    </div>
  );
};

export default StockDetailPage;
