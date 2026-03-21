import React, { useRef, useState, useEffect, useCallback } from 'react';
import { addTransaction, searchSymbols } from '../../api/client';
import type { TransactionCreate, SymbolSearchResult } from '../../api/client';
import { X, PlusCircle } from 'lucide-react';

interface TransactionModalProps {
  onSuccess: () => void;
}

const CASH_FLOW_TYPES = ['DEPOSIT', 'WITHDRAW'] as const;
const STOCK_TYPES = ['BUY', 'SELL', 'DIVIDEND', 'INTEREST'] as const;

function needsStockSelection(type: string): boolean {
  return (STOCK_TYPES as readonly string[]).includes(type);
}

const TransactionModal: React.FC<TransactionModalProps> = ({ onSuccess }) => {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [formData, setFormData] = useState<TransactionCreate>({
    ticker: '',
    type: 'BUY',
    shares: 0,
    price: 0,
    currency: 'USD',
    date: new Date().toISOString().split('T')[0],
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [searchText, setSearchText] = useState('');
  const [selectedStock, setSelectedStock] = useState<{ symbol: string; name: string } | null>(null);
  const [searchResults, setSearchResults] = useState<SymbolSearchResult[]>([]);
  const [searchLoading, setSearchLoading] = useState(false);

  const openModal = () => {
    dialogRef.current?.showModal();
  };

  const closeModal = () => {
    dialogRef.current?.close();
    resetForm();
  };

  const resetForm = () => {
    setFormData({
      ticker: '',
      type: 'BUY',
      shares: 0,
      price: 0,
      currency: 'USD',
      date: new Date().toISOString().split('T')[0],
    });
    setError(null);
    setSearchText('');
    setSelectedStock(null);
    setSearchResults([]);
    setSearchLoading(false);
  };

  const pickSymbol = useCallback((s: SymbolSearchResult) => {
    setSelectedStock({ symbol: s.symbol, name: s.name });
    setFormData((prev) => ({ ...prev, ticker: s.symbol }));
    setSearchText(s.symbol);
    setSearchResults([]);
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    const tickerUpper = formData.ticker.trim().toUpperCase();
    const data = { ...formData, ticker: tickerUpper || 'CASH' };

    if (needsStockSelection(formData.type)) {
      if (!selectedStock || data.ticker !== selectedStock.symbol) {
        setError('Select a stock from the search results. Typed tickers are not accepted without choosing a match.');
        setLoading(false);
        return;
      }
    }

    try {
      await addTransaction(data);
      onSuccess();
      closeModal();
    } catch (err: any) {
      console.error('Failed to add transaction:', err);
      setError(err.response?.data?.detail || 'Failed to add transaction. Check your inputs.');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    if (name === 'type') {
      if ((CASH_FLOW_TYPES as readonly string[]).includes(value)) {
        setFormData((prev) => ({
          ...prev,
          type: value,
          ticker: '',
          shares: 1,
          currency: 'ILA',
        }));
        setSearchText('');
        setSelectedStock(null);
        setSearchResults([]);
      } else {
        setFormData((prev) => ({ ...prev, type: value }));
      }
      return;
    }
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'shares' || name === 'price' ? parseFloat(value) || 0 : value,
    }));
  };

  const handleTickerSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const v = e.target.value;
    setSearchText(v);
    if (selectedStock && v.trim().toUpperCase() !== selectedStock.symbol) {
      setSelectedStock(null);
      setFormData((prev) => ({ ...prev, ticker: '' }));
    }
  };

  useEffect(() => {
    if (!needsStockSelection(formData.type)) {
      return;
    }
    const q = searchText.trim();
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
        if (!cancelled) {
          setSearchResults(r);
        }
      } catch {
        if (!cancelled) {
          setSearchResults([]);
        }
      } finally {
        if (!cancelled) {
          setSearchLoading(false);
        }
      }
    }, 300);

    return () => {
      cancelled = true;
      window.clearTimeout(t);
    };
  }, [searchText, formData.type, selectedStock]);

  // Close on backdrop click
  useEffect(() => {
    const dialog = dialogRef.current;
    const handleBackdropClick = (e: MouseEvent) => {
      if (e.target === dialog) {
        closeModal();
      }
    };
    dialog?.addEventListener('click', handleBackdropClick);
    return () => dialog?.removeEventListener('click', handleBackdropClick);
  }, []);

  const showStockSearch = needsStockSelection(formData.type);

  return (
    <>
      <button className="btn-add-transaction" onClick={openModal}>
        <PlusCircle size={18} />
        <span>Add Transaction</span>
      </button>

      <dialog ref={dialogRef} className="transaction-modal">
        <div className="modal-header">
          <h3>New Transaction</h3>
          <button type="button" className="btn-close" onClick={closeModal}>
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="modal-form">
          {error && <div className="form-error">{error}</div>}

          <div className="form-group">
            <label>Transaction Type</label>
            <select name="type" value={formData.type} onChange={handleChange}>
              <option value="BUY">BUY</option>
              <option value="SELL">SELL</option>
              <option value="DEPOSIT">DEPOSIT</option>
              <option value="WITHDRAW">WITHDRAW</option>
              <option value="DIVIDEND">DIVIDEND</option>
              <option value="INTEREST">INTEREST</option>
            </select>
          </div>

          <div className="form-group">
            {showStockSearch ? (
              <>
                <label>Stock</label>
                <div className="symbol-search-wrap">
                  <input
                    type="text"
                    autoComplete="off"
                    placeholder="Search ticker or company name…"
                    value={searchText}
                    onChange={handleTickerSearchChange}
                    aria-autocomplete="list"
                    aria-expanded={searchResults.length > 0}
                  />
                  {selectedStock && (
                    <div className="symbol-search-selected">
                      <span className="symbol-search-selected-name">{selectedStock.name}</span>
                    </div>
                  )}
                  {searchLoading && <div className="symbol-search-hint">Searching…</div>}
                  {searchResults.length > 0 && (
                    <ul className="symbol-search-results" role="listbox">
                      {searchResults.map((row) => (
                        <li key={row.symbol}>
                          <button
                            type="button"
                            className="symbol-search-item"
                            onClick={() => pickSymbol(row)}
                          >
                            <span className="symbol-search-ticker">{row.symbol}</span>
                            <span className="symbol-search-co">{row.name}</span>
                            {row.exchange ? (
                              <span className="symbol-search-exch">{row.exchange}</span>
                            ) : null}
                          </button>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </>
            ) : (
              <>
                <label>Cash transaction</label>
                <p className="symbol-search-cash-note">Ticker is not used for deposits or withdrawals.</p>
              </>
            )}
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Shares / Units</label>
              {(CASH_FLOW_TYPES as readonly string[]).includes(formData.type) ? (
                <>
                  <input type="number" value={1} disabled className="input-disabled" />
                  <p className="form-hint">Deposits and withdrawals use amount only (shares fixed to 1).</p>
                </>
              ) : (
                <input
                  type="number"
                  step="any"
                  name="shares"
                  value={formData.shares}
                  onChange={handleChange}
                  required
                />
              )}
            </div>
            <div className="form-group">
              <label>
                {(CASH_FLOW_TYPES as readonly string[]).includes(formData.type)
                  ? 'Amount (total)'
                  : 'Price per share / amount'}
              </label>
              <input
                type="number"
                step="any"
                name="price"
                value={formData.price}
                onChange={handleChange}
                required
              />
              {formData.currency === 'ILA' ? (
                <p className="form-hint">ILA = agorot (100 = ₪1). Not shekel majors.</p>
              ) : null}
              {formData.currency === 'ILS' ? (
                <p className="form-hint">ILS = shekel major units (e.g. 1500 = ₪1,500).</p>
              ) : null}
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Currency</label>
              <select name="currency" value={formData.currency} onChange={handleChange}>
                <option value="USD">USD</option>
                <option value="ILA">ILA (agorot)</option>
                <option value="ILS">ILS (shekels, major)</option>
              </select>
            </div>
            <div className="form-group">
              <label>Date</label>
              <input type="date" name="date" value={formData.date} onChange={handleChange} required />
            </div>
          </div>

          <div className="modal-footer">
            <button type="button" className="btn secondary" onClick={closeModal}>
              Cancel
            </button>
            <button type="submit" className="btn primary" disabled={loading}>
              {loading ? 'Processing...' : 'Add Transaction'}
            </button>
          </div>
        </form>
      </dialog>
    </>
  );
};

export default TransactionModal;
