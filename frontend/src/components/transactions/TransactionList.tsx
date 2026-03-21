import React, { useEffect, useState, useMemo, useCallback } from 'react';
import {
  fetchTransactions,
  deleteTransaction,
  deleteAllTransactions,
} from '../../api/client';
import type { Transaction, TransactionViewMode } from '../../api/client';
import {
  Trash2,
  RefreshCw,
  AlertCircle,
  ArrowUpRight,
  ArrowDownRight,
  PlusCircle,
  MinusCircle,
  Coins,
  Percent,
} from 'lucide-react';
import {
  displayQuoteCurrency,
  formatIlsParts,
  formatStoredPriceParts,
} from '../../utils/currencyFormat';
import { CurrencyPartsText } from '../shared/CurrencyPartsText';
import ConfirmModal from '../shared/ConfirmModal';

const TransactionList: React.FC = () => {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [filterType, setFilterType] = useState<string>('ALL');
  const [clearingAll, setClearingAll] = useState(false);
  const [txnView, setTxnView] = useState<TransactionViewMode>('raw');
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);
  const [confirmClearAllOpen, setConfirmClearAllOpen] = useState(false);

  const loadTransactions = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchTransactions(0, 500, txnView);
      setTransactions(data);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch transactions:', err);
      setError("Couldn't load transaction history.");
    } finally {
      setLoading(false);
    }
  }, [txnView]);

  const requestDelete = (id: number) => {
    setActionError(null);
    setConfirmDeleteId(id);
  };

  const runDelete = async () => {
    if (confirmDeleteId == null) return;
    const id = confirmDeleteId;
    setConfirmDeleteId(null);
    try {
      await deleteTransaction(id);
      setTransactions((prev) => prev.filter((t) => t.id !== id));
    } catch (err) {
      console.error('Failed to delete transaction:', err);
      setActionError("Couldn't delete this transaction.");
    }
  };

  const runDeleteAll = async () => {
    setConfirmClearAllOpen(false);
    setClearingAll(true);
    setActionError(null);
    try {
      await deleteAllTransactions();
      setTransactions([]);
    } catch (err) {
      console.error('Failed to delete all transactions:', err);
      setActionError("Couldn't delete all transactions.");
    } finally {
      setClearingAll(false);
    }
  };

  useEffect(() => {
    void loadTransactions();
  }, [loadTransactions]);

  const filteredTransactions = useMemo(() => {
    if (filterType === 'ALL') return transactions;
    return transactions.filter(t => t.type === filterType);
  }, [transactions, filterType]);

  const formatILS = (val: number) => <CurrencyPartsText parts={formatIlsParts(val)} />;

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'BUY': return <ArrowUpRight size={14} />;
      case 'SELL': return <ArrowDownRight size={14} />;
      case 'DEPOSIT': return <PlusCircle size={14} />;
      case 'WITHDRAW': return <MinusCircle size={14} />;
      case 'DIVIDEND': return <Coins size={14} />;
      case 'INTEREST': return <Percent size={14} />;
      default: return null;
    }
  };

  if (loading) {
    return (
      <div className="loading-state">
        <RefreshCw className="spin" size={48} />
        <p>Loading transactions…</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-state card">
        <AlertCircle size={48} color="var(--pnl-down)" />
        <p>{error}</p>
        <button className="btn primary" onClick={() => loadTransactions()}>Retry</button>
      </div>
    );
  }

  return (
    <div className="transaction-list-view">
      {confirmDeleteId !== null ? (
        <ConfirmModal
          title="Delete transaction?"
          message="This removes the transaction from your ledger. This cannot be undone."
          confirmLabel="Delete"
          onCancel={() => setConfirmDeleteId(null)}
          onConfirm={runDelete}
        />
      ) : null}
      {confirmClearAllOpen ? (
        <ConfirmModal
          title="Delete all transactions?"
          message="Every transaction will be removed and portfolio history will be cleared. This cannot be undone."
          confirmLabel="Delete all"
          onCancel={() => setConfirmClearAllOpen(false)}
          onConfirm={runDeleteAll}
        />
      ) : null}

      <div className="transaction-controls">
        <div className="txn-view-toggle" role="group" aria-label="Transaction share display">
          <span className="txn-view-label">Display:</span>
          <button
            type="button"
            className={`txn-view-btn ${txnView === 'raw' ? 'active' : ''}`}
            aria-pressed={txnView === 'raw'}
            onClick={() => setTxnView('raw')}
          >
            As recorded
          </button>
          <button
            type="button"
            className={`txn-view-btn ${txnView === 'adjusted' ? 'active' : ''}`}
            aria-pressed={txnView === 'adjusted'}
            onClick={() => setTxnView('adjusted')}
          >
            Split-adjusted
          </button>
        </div>
        <div className="filter-group">
          <label htmlFor="type-filter">Filter by Type:</label>
          <select 
            id="type-filter" 
            value={filterType} 
            onChange={(e) => setFilterType(e.target.value)}
          >
            <option value="ALL">All Types</option>
            <option value="BUY">BUY</option>
            <option value="SELL">SELL</option>
            <option value="DEPOSIT">DEPOSIT</option>
            <option value="WITHDRAW">WITHDRAW</option>
            <option value="DIVIDEND">DIVIDEND</option>
            <option value="INTEREST">INTEREST</option>
          </select>
        </div>
        
        <div className="transaction-controls-actions">
          {actionError ? <div className="form-error inline-action-error">{actionError}</div> : null}
          <button
            type="button"
            className="btn-delete-all"
            onClick={() => setConfirmClearAllOpen(true)}
            disabled={loading || clearingAll || transactions.length === 0}
            title="Remove every transaction"
          >
            <Trash2 size={16} />
            <span>{clearingAll ? 'Clearing…' : 'Delete all'}</span>
          </button>
          <button 
            className={`btn-refresh ${loading ? 'loading' : ''}`} 
            onClick={() => loadTransactions()}
            disabled={loading}
          >
            <RefreshCw size={16} className={loading ? 'spin' : ''} />
            <span>{loading ? 'Refreshing…' : 'Refresh List'}</span>
          </button>
        </div>
      </div>

      <div className="card table-card">
        <h3>Transaction History</h3>
        <div className="table-wrapper">
          <table className="holdings-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Ticker</th>
                <th>Type</th>
                <th>Shares</th>
                <th>Price</th>
                <th>Currency</th>
                <th>Total (₪)</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredTransactions.length === 0 ? (
                <tr>
                  <td colSpan={8} className="empty-state padded">
                    No transactions found matching your criteria.
                  </td>
                </tr>
              ) : (
                filteredTransactions.map((t) => (
                  <tr key={t.id} className="table-row">
                    <td>{new Date(t.date).toLocaleDateString()}</td>
                    <td className="ticker">{t.ticker}</td>
                    <td>
                      <span className={`badge ${t.type.toLowerCase()}`}>
                        {getTypeIcon(t.type)}
                        {t.type}
                      </span>
                    </td>
                    <td>{Number(t.shares).toLocaleString()}</td>
                    <td>
                      <CurrencyPartsText parts={formatStoredPriceParts(t.price, t.currency)} />
                    </td>
                    <td className="currency-code-cell">{displayQuoteCurrency(t.currency || 'USD')}</td>
                    <td>{formatILS(t.ils_value)}</td>
                    <td>
                      <button
                        type="button"
                        className="btn-delete"
                        onClick={() => requestDelete(t.id)}
                        title="Delete transaction"
                        aria-label="Delete transaction"
                      >
                        <Trash2 size={16} />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default TransactionList;
