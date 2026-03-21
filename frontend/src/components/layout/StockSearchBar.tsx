import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search } from 'lucide-react';
import { searchSymbols } from '../../api/client';
import type { SymbolSearchResult } from '../../api/client';

const DEBOUNCE_MS = 350;

const StockSearchBar: React.FC = () => {
  const navigate = useNavigate();
  const [q, setQ] = useState('');
  const [results, setResults] = useState<SymbolSearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const t = q.trim();
    if (t.length < 1) {
      setResults([]);
      setLoading(false);
      return;
    }
    let cancelled = false;
    setLoading(true);
    const id = window.setTimeout(async () => {
      try {
        const rows = await searchSymbols(t, 12);
        if (!cancelled) {
          setResults(rows);
          setOpen(true);
        }
      } catch {
        if (!cancelled) {
          setResults([]);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }, DEBOUNCE_MS);
    return () => {
      cancelled = true;
      window.clearTimeout(id);
    };
  }, [q]);

  useEffect(() => {
    const onDoc = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onDoc);
    return () => document.removeEventListener('mousedown', onDoc);
  }, []);

  const pick = useCallback(
    (row: SymbolSearchResult) => {
      setQ('');
      setResults([]);
      setOpen(false);
      navigate(`/stock/${encodeURIComponent(row.symbol)}`);
    },
    [navigate],
  );

  return (
    <div className="stock-search-bar" ref={wrapRef}>
      <div className="stock-search-input-wrap">
        <Search size={18} className="stock-search-icon" aria-hidden />
        <input
          type="search"
          autoComplete="off"
          placeholder="Search stocks…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onFocus={() => results.length > 0 && setOpen(true)}
          aria-label="Search stocks"
          className="stock-search-input"
        />
        {loading ? <span className="stock-search-hint">…</span> : null}
      </div>
      {open && results.length > 0 ? (
        <ul className="stock-search-dropdown" role="listbox">
          {results.map((row) => (
            <li key={row.symbol}>
              <button type="button" className="stock-search-item" onClick={() => pick(row)}>
                <span className="stock-search-sym">{row.symbol}</span>
                <span className="stock-search-name">{row.name}</span>
                {row.exchange ? <span className="stock-search-ex">{row.exchange}</span> : null}
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
};

export default StockSearchBar;
