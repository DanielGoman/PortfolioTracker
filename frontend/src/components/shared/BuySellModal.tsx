import React, { useCallback, useEffect, useRef, useState } from 'react';
import { X, PlusCircle, ChevronUp, ChevronDown } from 'lucide-react';
import {
  addTransaction,
  fetchQuoteCurrency,
  fetchSettings,
  searchSymbols,
} from '../../api/client';
import type { SymbolSearchResult, TransactionCreate } from '../../api/client';
import { displayQuoteCurrency } from '../../utils/currencyFormat';
import DatePickerField from './DatePickerField';

interface BuySellModalProps {
  onSuccess: () => void;
}

function toYmd(d: Date): string {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

/** Map Yahoo quote + user majors/agorot inputs to API storage. */
function toStoredEquityFields(
  quoteRaw: string,
  pricePerShareUser: number,
  commission?: number,
  tax?: number,
): Pick<TransactionCreate, 'currency' | 'price' | 'commission' | 'tax'> {
  const q = (quoteRaw || 'USD').toUpperCase();
  if (q === 'ILS') {
    return {
      currency: 'ILA',
      price: pricePerShareUser * 100,
      commission: commission != null && commission > 0 ? commission * 100 : undefined,
      tax: tax != null && tax > 0 ? tax * 100 : undefined,
    };
  }
  if (q === 'ILA') {
    return {
      currency: 'ILA',
      price: pricePerShareUser,
      commission: commission != null && commission > 0 ? commission : undefined,
      tax: tax != null && tax > 0 ? tax : undefined,
    };
  }
  return {
    currency: 'USD',
    price: pricePerShareUser,
    commission: commission != null && commission > 0 ? commission : undefined,
    tax: tax != null && tax > 0 ? tax : undefined,
  };
}

function roundTaxDisplay(n: number): string {
  if (!Number.isFinite(n) || n <= 0) return '';
  const rounded = Math.round(n * 10000) / 10000;
  return String(rounded);
}

const BuySellModal: React.FC<BuySellModalProps> = ({ onSuccess }) => {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [tradeType, setTradeType] = useState<'BUY' | 'SELL'>('BUY');
  const [tradeDate, setTradeDate] = useState(() => new Date());
  const [searchText, setSearchText] = useState('');
  const [selectedStock, setSelectedStock] = useState<{ symbol: string; name: string } | null>(null);
  const [searchResults, setSearchResults] = useState<SymbolSearchResult[]>([]);
  const [searchLoading, setSearchLoading] = useState(false);
  const [quoteRaw, setQuoteRaw] = useState<string>('USD');
  const [sharesInput, setSharesInput] = useState('');
  const [priceInput, setPriceInput] = useState('');
  const [commissionInput, setCommissionInput] = useState('');
  const [taxInput, setTaxInput] = useState('');
  const [taxTouched, setTaxTouched] = useState(false);
  const [taxEntryMode, setTaxEntryMode] = useState<'percent' | 'amount'>('amount');
  const [defaultTaxRate, setDefaultTaxRate] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const displayCcy = displayQuoteCurrency(quoteRaw);

  const openModal = () => {
    void fetchSettings()
      .then((s) => setDefaultTaxRate(s.default_sell_tax_rate))
      .catch(() => setDefaultTaxRate(0));
    dialogRef.current?.showModal();
  };

  const resetForm = () => {
    setTradeType('BUY');
    setTradeDate(new Date());
    setSearchText('');
    setSelectedStock(null);
    setSearchResults([]);
    setQuoteRaw('USD');
    setSharesInput('');
    setPriceInput('');
    setCommissionInput('');
    setTaxInput('');
    setTaxTouched(false);
    setTaxEntryMode('amount');
    setError(null);
  };

  const closeModal = () => {
    dialogRef.current?.close();
    resetForm();
  };

  const pickSymbol = useCallback(async (s: SymbolSearchResult) => {
    setSelectedStock({ symbol: s.symbol, name: s.name });
    setSearchText(s.symbol);
    setSearchResults([]);
    try {
      const c = await fetchQuoteCurrency(s.symbol);
      setQuoteRaw(c || 'USD');
    } catch {
      setQuoteRaw('USD');
    }
  }, []);

  useEffect(() => {
    if (tradeType !== 'SELL' || taxTouched) return;
    if (taxEntryMode === 'percent') {
      if (defaultTaxRate <= 0) return;
      setTaxInput(roundTaxDisplay(defaultTaxRate * 100));
      return;
    }
    const sh = Number(sharesInput);
    const px = Number(priceInput);
    if (!Number.isFinite(sh) || sh <= 0 || !Number.isFinite(px) || px <= 0 || defaultTaxRate <= 0) {
      return;
    }
    const proceeds = sh * px;
    const suggested = proceeds * defaultTaxRate;
    const rounded = Math.round(suggested * 10000) / 10000;
    setTaxInput(rounded > 0 ? String(rounded) : '');
  }, [tradeType, sharesInput, priceInput, defaultTaxRate, taxTouched, taxEntryMode]);

  const changeTaxEntryMode = (next: 'percent' | 'amount') => {
    if (next === taxEntryMode) return;
    const sh = Number(sharesInput);
    const px = Number(priceInput);
    const proceeds =
      Number.isFinite(sh) && sh > 0 && Number.isFinite(px) && px > 0 ? sh * px : 0;
    const raw = Number(taxInput);
    if (proceeds > 0 && taxInput.trim() !== '' && Number.isFinite(raw)) {
      if (taxEntryMode === 'amount' && next === 'percent') {
        setTaxInput(roundTaxDisplay((raw / proceeds) * 100));
      } else if (taxEntryMode === 'percent' && next === 'amount') {
        setTaxInput(roundTaxDisplay((raw / 100) * proceeds));
      }
    } else {
      setTaxInput('');
      setTaxTouched(false);
    }
    setTaxEntryMode(next);
  };

  useEffect(() => {
    if (tradeType === 'BUY') {
      setTaxInput('');
    }
    setTaxTouched(false);
  }, [tradeType]);

  useEffect(() => {
    const q = searchText.trim();
    if (!selectedStock || q.toUpperCase() !== selectedStock.symbol) {
      // allow search
    }
    if (q.length < 1) {
      setSearchResults([]);
      return;
    }
    if (selectedStock && q.toUpperCase() === selectedStock.symbol) {
      setSearchResults([]);
      return;
    }
    let cancelled = false;
    const t = window.setTimeout(async () => {
      setSearchLoading(true);
      try {
        const r = await searchSymbols(q);
        if (!cancelled) setSearchResults(r);
      } catch {
        if (!cancelled) setSearchResults([]);
      } finally {
        if (!cancelled) setSearchLoading(false);
      }
    }, 300);
    return () => {
      cancelled = true;
      window.clearTimeout(t);
    };
  }, [searchText, selectedStock]);

  useEffect(() => {
    const dialog = dialogRef.current;
    const handleBackdropClick = (e: MouseEvent) => {
      if (e.target === dialog) closeModal();
    };
    dialog?.addEventListener('click', handleBackdropClick);
    return () => dialog?.removeEventListener('click', handleBackdropClick);
  }, []);

  const bumpShares = (delta: number) => {
    const n = Number(sharesInput);
    const base = Number.isFinite(n) && n > 0 ? Math.floor(n) : 0;
    const next = Math.max(0, base + delta);
    setSharesInput(next > 0 ? String(next) : '');
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (!selectedStock) {
      setError('Select a stock from the search results.');
      return;
    }
    const shares = Number(sharesInput);
    const price = Number(priceInput);
    if (!Number.isFinite(shares) || shares <= 0) {
      setError('Enter a valid number of shares.');
      return;
    }
    if (!Number.isFinite(price) || price <= 0) {
      setError('Enter a valid price per share.');
      return;
    }
    const commission = commissionInput.trim() === '' ? undefined : Number(commissionInput);
    if (commission != null && (!Number.isFinite(commission) || commission < 0)) {
      setError('Commission must be a non-negative number.');
      return;
    }
    let tax: number | undefined;
    if (tradeType === 'SELL') {
      if (taxInput.trim() === '') {
        tax = undefined;
      } else if (taxEntryMode === 'percent') {
        const pct = Number(taxInput);
        if (!Number.isFinite(pct) || pct < 0) {
          setError('Tax percent must be a non-negative number.');
          return;
        }
        const proceeds = shares * price;
        tax = (proceeds * pct) / 100;
      } else {
        tax = Number(taxInput);
        if (!Number.isFinite(tax) || tax < 0) {
          setError('Tax must be a non-negative number.');
          return;
        }
      }
    }

    const stored = toStoredEquityFields(quoteRaw, price, commission, tax);

    const payload: TransactionCreate = {
      ticker: selectedStock.symbol,
      type: tradeType,
      shares,
      price: stored.price,
      currency: stored.currency,
      date: toYmd(tradeDate),
      commission: stored.commission ?? null,
      tax: stored.tax ?? null,
    };

    setLoading(true);
    try {
      await addTransaction(payload);
      onSuccess();
      closeModal();
    } catch (err: unknown) {
      const ax = err as { response?: { data?: { detail?: string } } };
      console.error('Failed to add transaction:', err);
      setError(ax.response?.data?.detail || "Couldn't add transaction. Check your inputs.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button type="button" className="btn-sidebar-action btn-primary-soft" onClick={openModal}>
        <PlusCircle size={18} />
        <span>Buy / Sell</span>
      </button>

      <dialog ref={dialogRef} className="transaction-modal">
        <div className="modal-header">
          <h3>Buy or sell</h3>
          <button type="button" className="btn-close" aria-label="Close" onClick={closeModal}>
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="modal-form">
          {error ? <div className="form-error">{error}</div> : null}

          <div className="form-group">
            <label>Type</label>
            <div className="segmented-control">
              <button
                type="button"
                className={tradeType === 'BUY' ? 'segment-active-positive' : ''}
                onClick={() => setTradeType('BUY')}
              >
                Buy
              </button>
              <button
                type="button"
                className={tradeType === 'SELL' ? 'segment-active-negative' : ''}
                onClick={() => setTradeType('SELL')}
              >
                Sell
              </button>
            </div>
          </div>

          <div className="form-group">
            <label>Stock</label>
            <div className="symbol-search-wrap">
              <input
                type="text"
                autoComplete="off"
                placeholder="Search symbol, name, or ticker…"
                value={searchText}
                onChange={(e) => {
                  const v = e.target.value;
                  setSearchText(v);
                  if (selectedStock && v.trim().toUpperCase() !== selectedStock.symbol) {
                    setSelectedStock(null);
                    setQuoteRaw('USD');
                  }
                }}
                aria-autocomplete="list"
                aria-expanded={searchResults.length > 0}
              />
              {selectedStock ? (
                <div className="symbol-search-selected">
                  <span className="symbol-search-selected-name">{selectedStock.name}</span>
                </div>
              ) : null}
              {searchLoading ? <div className="symbol-search-hint">Searching…</div> : null}
              {searchResults.length > 0 ? (
                <ul className="symbol-search-results" role="listbox">
                  {searchResults.map((row) => (
                    <li key={row.symbol}>
                      <button
                        type="button"
                        className="symbol-search-item"
                        onClick={() => void pickSymbol(row)}
                      >
                        <span className="symbol-search-ticker">{row.symbol}</span>
                        <span className="symbol-search-co">{row.name}</span>
                        {row.exchange ? <span className="symbol-search-exch">{row.exchange}</span> : null}
                      </button>
                    </li>
                  ))}
                </ul>
              ) : null}
            </div>
          </div>

          {selectedStock ? (
            <div className="form-group quote-currency-readonly">
              <label>Quote currency</label>
              <div className="readonly-pill">{displayCcy}</div>
              <p className="form-hint subtle">
                {quoteRaw === 'ILS'
                  ? 'Yahoo maps this ticker to shekels; amounts in majors per share (stored as agorot).'
                  : quoteRaw === 'ILA'
                    ? 'Per-share amounts in agorot (100 = ₪1).'
                    : 'Per-share amounts in US dollars ($).'}
              </p>
            </div>
          ) : null}

          <div className="form-row">
            <div className="form-group">
              <label>Shares / units</label>
              <div className="number-with-steppers">
                <input
                  type="text"
                  inputMode="decimal"
                  className="number-stepper-input"
                  value={sharesInput}
                  onChange={(e) => setSharesInput(e.target.value)}
                  required
                />
                <div className="number-steppers">
                  <button type="button" className="stepper-btn" onClick={() => bumpShares(1)} aria-label="Increase by 1">
                    <ChevronUp size={18} />
                  </button>
                  <button
                    type="button"
                    className="stepper-btn"
                    onClick={() => bumpShares(-1)}
                    aria-label="Decrease by 1"
                  >
                    <ChevronDown size={18} />
                  </button>
                </div>
              </div>
            </div>
            <div className="form-group">
              <label>Price per share</label>
              <input
                type="text"
                inputMode="decimal"
                name="price"
                value={priceInput}
                onChange={(e) => setPriceInput(e.target.value)}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label>Commission (optional)</label>
            <input
              type="text"
              inputMode="decimal"
              value={commissionInput}
              onChange={(e) => setCommissionInput(e.target.value)}
            />
          </div>

          {tradeType === 'SELL' ? (
            <div className="form-group">
              <label>Tax (optional)</label>
              <div className="segmented-control segmented-narrow" role="group" aria-label="Tax entry mode">
                <button
                  type="button"
                  className={taxEntryMode === 'percent' ? 'active' : ''}
                  onClick={() => changeTaxEntryMode('percent')}
                >
                  Percent
                </button>
                <button
                  type="button"
                  className={taxEntryMode === 'amount' ? 'active' : ''}
                  onClick={() => changeTaxEntryMode('amount')}
                >
                  Fixed amount
                </button>
              </div>
              <div className="input-with-suffix">
                <input
                  type="text"
                  inputMode="decimal"
                  value={taxInput}
                  placeholder={
                    defaultTaxRate > 0
                      ? undefined
                      : taxEntryMode === 'percent'
                        ? '25'
                        : '25%'
                  }
                  onChange={(e) => {
                    setTaxTouched(true);
                    setTaxInput(e.target.value);
                  }}
                  aria-label={taxEntryMode === 'percent' ? 'Tax as percent of proceeds' : 'Tax as fixed amount'}
                />
                {taxEntryMode === 'percent' ? <span className="field-suffix">%</span> : null}
              </div>
              <p className="form-hint subtle">
                {taxEntryMode === 'percent'
                  ? 'Percent of gross proceeds (shares × price). Default matches your saved sell tax rate when set.'
                  : `Fixed tax in ${displayCcy} quote units (same as commission). Default is proceeds × your saved rate when set.`}
              </p>
            </div>
          ) : null}

          <DatePickerField label="Trade date" value={tradeDate} onChange={setTradeDate} />

          <div className="modal-footer">
            <button type="button" className="btn secondary" onClick={closeModal}>
              Cancel
            </button>
            <button type="submit" className="btn primary" disabled={loading}>
              {loading ? 'Saving…' : 'Save'}
            </button>
          </div>
        </form>
      </dialog>
    </>
  );
};

export default BuySellModal;
