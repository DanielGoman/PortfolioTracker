import React, { useRef, useState, useEffect } from 'react';
import { addTransaction } from '../../api/client';
import type { TransactionCreate } from '../../api/client';
import { X, PlusCircle } from 'lucide-react';

interface TransactionModalProps {
  onSuccess: () => void;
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
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    // Normalize ticker
    const data = { ...formData, ticker: formData.ticker.toUpperCase() || 'CASH' };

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
    setFormData(prev => ({
      ...prev,
      [name]: name === 'shares' || name === 'price' ? parseFloat(value) || 0 : value
    }));
  };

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

  return (
    <>
      <button className="btn-add-transaction" onClick={openModal}>
        <PlusCircle size={18} />
        <span>Add Transaction</span>
      </button>

      <dialog ref={dialogRef} className="transaction-modal">
        <div className="modal-header">
          <h3>New Transaction</h3>
          <button className="btn-close" onClick={closeModal}><X size={20} /></button>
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
            <label>Ticker (e.g. AAPL, leave blank for Cash)</label>
            <input 
              type="text" 
              name="ticker" 
              placeholder="AAPL" 
              value={formData.ticker} 
              onChange={handleChange}
              disabled={['DEPOSIT', 'WITHDRAW'].includes(formData.type)}
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Shares / Units</label>
              <input 
                type="number" 
                step="any" 
                name="shares" 
                value={formData.shares} 
                onChange={handleChange} 
                required 
              />
            </div>
            <div className="form-group">
              <label>Price per Share / Amount</label>
              <input 
                type="number" 
                step="any" 
                name="price" 
                value={formData.price} 
                onChange={handleChange} 
                required 
              />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Currency</label>
              <select name="currency" value={formData.currency} onChange={handleChange}>
                <option value="USD">USD</option>
                <option value="ILS">ILS</option>
                <option value="EUR">EUR</option>
                <option value="GBP">GBP</option>
              </select>
            </div>
            <div className="form-group">
              <label>Date</label>
              <input 
                type="date" 
                name="date" 
                value={formData.date} 
                onChange={handleChange} 
                required 
              />
            </div>
          </div>

          <div className="modal-footer">
            <button type="button" className="btn secondary" onClick={closeModal}>Cancel</button>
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
