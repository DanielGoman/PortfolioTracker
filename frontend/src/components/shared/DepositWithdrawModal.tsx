import React, { useEffect, useRef, useState } from 'react';
import { X, Wallet } from 'lucide-react';
import { addTransaction } from '../../api/client';
import type { TransactionCreate } from '../../api/client';
import DatePickerField from './DatePickerField';

interface DepositWithdrawModalProps {
  onSuccess: () => void;
}

function toYmd(d: Date): string {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

const DepositWithdrawModal: React.FC<DepositWithdrawModalProps> = ({ onSuccess }) => {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [flowType, setFlowType] = useState<'DEPOSIT' | 'WITHDRAW'>('DEPOSIT');
  const [currency, setCurrency] = useState<'USD' | 'ILA'>('USD');
  const [amountInput, setAmountInput] = useState('');
  const [commissionInput, setCommissionInput] = useState('');
  const [txDate, setTxDate] = useState(() => new Date());
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const openModal = () => dialogRef.current?.showModal();

  const resetForm = () => {
    setFlowType('DEPOSIT');
    setCurrency('USD');
    setAmountInput('');
    setCommissionInput('');
    setTxDate(new Date());
    setError(null);
  };

  const closeModal = () => {
    dialogRef.current?.close();
    resetForm();
  };

  useEffect(() => {
    const dialog = dialogRef.current;
    const handleBackdropClick = (e: MouseEvent) => {
      if (e.target === dialog) closeModal();
    };
    dialog?.addEventListener('click', handleBackdropClick);
    return () => dialog?.removeEventListener('click', handleBackdropClick);
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const amount = Number(amountInput);
    if (!Number.isFinite(amount) || amount <= 0) {
      setError('Enter a valid amount.');
      return;
    }
    const commission = commissionInput.trim() === '' ? undefined : Number(commissionInput);
    if (commission != null && (!Number.isFinite(commission) || commission < 0)) {
      setError('Commission must be a non-negative number.');
      return;
    }

    let price = amount;
    let commStored: number | null | undefined = commission;
    if (currency === 'ILA') {
      price = amount * 100;
      commStored = commission != null ? commission * 100 : undefined;
    }

    const payload: TransactionCreate = {
      ticker: 'CASH',
      type: flowType,
      shares: 1,
      price,
      currency,
      date: toYmd(txDate),
      commission: commStored ?? null,
    };

    setLoading(true);
    try {
      await addTransaction(payload);
      onSuccess();
      closeModal();
    } catch (err: unknown) {
      const ax = err as { response?: { data?: { detail?: string } } };
      console.error(err);
      setError(ax.response?.data?.detail || "Couldn't save cash movement.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button type="button" className="btn-sidebar-action btn-secondary-soft" onClick={openModal}>
        <Wallet size={18} />
        <span>Deposit / Withdraw</span>
      </button>

      <dialog ref={dialogRef} className="transaction-modal">
        <div className="modal-header">
          <h3>Deposit or withdraw</h3>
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
                className={flowType === 'DEPOSIT' ? 'segment-active-positive' : ''}
                onClick={() => setFlowType('DEPOSIT')}
              >
                Deposit
              </button>
              <button
                type="button"
                className={flowType === 'WITHDRAW' ? 'segment-active-negative' : ''}
                onClick={() => setFlowType('WITHDRAW')}
              >
                Withdraw
              </button>
            </div>
          </div>

          <div className="form-group">
            <label>Amount</label>
            <input
              type="text"
              inputMode="decimal"
              value={amountInput}
              onChange={(e) => setAmountInput(e.target.value)}
              required
            />
            <p className="form-hint subtle">
              {currency === 'ILA'
                ? 'Enter amount in shekel majors (e.g. 1500 = ₪1,500; stored as agorot in the ledger).'
                : 'Amount in US dollars ($).'}
            </p>
          </div>

          <div className="form-group">
            <label>Currency</label>
            <select
              className="currency-deposit-select"
              value={currency}
              onChange={(e) => setCurrency(e.target.value as 'USD' | 'ILA')}
            >
              <option value="USD">$</option>
              <option value="ILA">₪</option>
            </select>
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

          <DatePickerField label="Date" value={txDate} onChange={setTxDate} />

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

export default DepositWithdrawModal;
