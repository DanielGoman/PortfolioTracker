import React, { useEffect, useRef } from 'react';

export interface ConfirmModalProps {
  title?: string;
  message: string;
  confirmLabel?: string;
  cancelLabel?: string;
  onConfirm: () => void | Promise<void>;
  onCancel: () => void;
}

/**
 * Reusable destructive confirmation (replaces window.confirm).
 * Mount only when needed; calls showModal() on mount and close() on unmount.
 */
const ConfirmModal: React.FC<ConfirmModalProps> = ({
  title = 'Confirm',
  message,
  confirmLabel = 'Delete',
  cancelLabel = 'Cancel',
  onConfirm,
  onCancel,
}) => {
  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const el = dialogRef.current;
    if (!el) return;
    try {
      if (!el.open) el.showModal();
    } catch {
      /* strict mode / double open */
    }
    return () => {
      try {
        if (el.open) el.close();
      } catch {
        /* noop */
      }
    };
  }, []);

  return (
    <dialog
      ref={dialogRef}
      className="confirm-modal"
      onCancel={(e) => {
        e.preventDefault();
        onCancel();
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) onCancel();
      }}
    >
      <div className="confirm-modal-inner" onClick={(e) => e.stopPropagation()}>
        <h3 className="confirm-modal-title">{title}</h3>
        <p className="confirm-modal-message">{message}</p>
        <div className="confirm-modal-actions">
          <button type="button" className="btn secondary" onClick={onCancel}>
            {cancelLabel}
          </button>
          <button
            type="button"
            className="btn destructive"
            onClick={() => {
              void Promise.resolve(onConfirm()).catch(console.error);
            }}
          >
            {confirmLabel}
          </button>
        </div>
      </div>
    </dialog>
  );
};

export default ConfirmModal;
