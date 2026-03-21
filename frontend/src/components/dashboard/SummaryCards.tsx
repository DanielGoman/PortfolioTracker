import React, { useCallback, useLayoutEffect, useMemo, useRef, useState } from 'react';
import type { PortfolioSummary, Position } from '../../api/client';
import { TrendingUp, TrendingDown, Wallet, BarChart3 } from 'lucide-react';
import { formatIlsParts } from '../../utils/currencyFormat';
import { CurrencyPartsText } from '../shared/CurrencyPartsText';

interface SummaryCardsProps {
  summary: PortfolioSummary;
  positions: Position[];
}

const POPOVER_W = 280;

function usePopoverAnchor() {
  const anchorRef = useRef<HTMLDivElement>(null);
  const closeTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const [open, setOpen] = useState(false);
  const [coords, setCoords] = useState({ top: 0, left: 0 });
  const prefersHover = useMemo(
    () => typeof window !== 'undefined' && window.matchMedia('(hover: hover)').matches,
    [],
  );

  const cancelClose = useCallback(() => {
    if (closeTimerRef.current != null) {
      clearTimeout(closeTimerRef.current);
      closeTimerRef.current = null;
    }
  }, []);

  const scheduleClose = useCallback(() => {
    cancelClose();
    closeTimerRef.current = window.setTimeout(() => setOpen(false), 200);
  }, [cancelClose]);

  const updatePosition = useCallback(() => {
    const el = anchorRef.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const margin = 8;
    let left = r.left;
    let top = r.bottom + margin;
    if (left + POPOVER_W > window.innerWidth - margin) {
      left = Math.max(margin, window.innerWidth - POPOVER_W - margin);
    }
    const estH = 220;
    if (top + estH > window.innerHeight - margin) {
      top = Math.max(margin, r.top - estH - margin);
    }
    setCoords({ top, left });
  }, []);

  useLayoutEffect(() => {
    if (!open) return;
    updatePosition();
    const onScroll = () => updatePosition();
    const onResize = () => updatePosition();
    window.addEventListener('scroll', onScroll, true);
    window.addEventListener('resize', onResize);
    return () => {
      window.removeEventListener('scroll', onScroll, true);
      window.removeEventListener('resize', onResize);
    };
  }, [open, updatePosition]);

  useLayoutEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (anchorRef.current?.contains(e.target as Node)) return;
      const pop = document.querySelector('.summary-card-popover');
      if (pop?.contains(e.target as Node)) return;
      setOpen(false);
    };
    document.addEventListener('mousedown', onDown);
    return () => document.removeEventListener('mousedown', onDown);
  }, [open]);

  const onEnter = () => {
    cancelClose();
    if (prefersHover) {
      setOpen(true);
    }
  };
  const onLeave = () => {
    if (prefersHover) {
      scheduleClose();
    }
  };
  const onCardClick = () => {
    if (!prefersHover) {
      cancelClose();
      setOpen((v) => !v);
    }
  };

  return {
    anchorRef,
    open,
    coords,
    onEnter,
    onLeave,
    onCardClick,
    cancelClose,
    scheduleClose,
    prefersHover,
  };
}

interface SummaryCardShellProps {
  title: string;
  value: React.ReactNode;
  tone?: 'neutral' | 'up' | 'down';
  icon: React.ReactNode;
  popover: React.ReactNode;
}

const SummaryCardShell: React.FC<SummaryCardShellProps> = ({ title, value, tone = 'neutral', icon, popover }) => {
  const {
    anchorRef,
    open,
    coords,
    onEnter,
    onLeave,
    onCardClick,
    cancelClose,
    scheduleClose,
    prefersHover,
  } = usePopoverAnchor();
  const toneClass = tone === 'up' ? 'up' : tone === 'down' ? 'down' : '';

  return (
    <>
      <div
        ref={anchorRef}
        className={`card summary-card summary-card-compact ${toneClass}`}
        onMouseEnter={onEnter}
        onMouseLeave={onLeave}
        onClick={onCardClick}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            onCardClick();
          }
        }}
        role="button"
        tabIndex={0}
        aria-expanded={open}
      >
        <div className="card-icon">{icon}</div>
        <div className="card-content summary-card-value-only">
          <span className="summary-card-title">{title}</span>
          <div className="value">{value}</div>
        </div>
      </div>
      {open ? (
        <div
          className="summary-card-popover"
          style={{
            position: 'fixed',
            top: coords.top,
            left: coords.left,
            width: POPOVER_W,
            zIndex: 2000,
          }}
          onMouseEnter={cancelClose}
          onMouseLeave={prefersHover ? scheduleClose : undefined}
        >
          {popover}
        </div>
      ) : null}
    </>
  );
};

const SummaryCards: React.FC<SummaryCardsProps> = ({ summary, positions }) => {
  const formatCurrency = (val: number) => <CurrencyPartsText parts={formatIlsParts(val)} />;

  const equityMarketValue = useMemo(
    () => positions.reduce((s, p) => s + p.market_value, 0),
    [positions],
  );
  const costBasis = useMemo(
    () => positions.reduce((s, p) => s + p.shares * p.average_cost, 0),
    [positions],
  );

  const dayContributors = useMemo(() => {
    return [...positions]
      .sort((a, b) => Math.abs(b.day_change) - Math.abs(a.day_change))
      .slice(0, 5);
  }, [positions]);

  const invested = summary.invested_capital_ils;
  const pnlPct =
    invested > 0 ? ((summary.total_pnl_ils / invested) * 100).toFixed(1) : null;

  const totalPnlDisplay = (
    <>
      {formatCurrency(summary.total_pnl_ils)}
      {pnlPct != null ? (
        <span className="summary-inline-pct">
          {' '}
          ({summary.total_pnl_ils >= 0 ? '+' : ''}
          {pnlPct}%)
        </span>
      ) : null}
    </>
  );

  return (
    <div className="summary-grid">
      <SummaryCardShell
        title="Total Value"
        value={formatCurrency(summary.total_value_ils)}
        icon={<BarChart3 size={24} />}
        popover={
          <div className="summary-popover-inner">
            <p className="summary-popover-lead">How this total is built</p>
            <ul className="summary-popover-list">
              <li>Invested in holdings (cost basis): {formatCurrency(costBasis)}</li>
              <li>Unrealized gain on holdings: {formatCurrency(summary.unrealized_pnl_ils)}</li>
              <li className="subtle">
                Equity at market: {formatCurrency(equityMarketValue)} (cost + unrealized)
              </li>
              <li>Cash balance: {formatCurrency(summary.cash_balance_ils)}</li>
            </ul>
          </div>
        }
      />

      <SummaryCardShell
        title="Total P&L"
        value={totalPnlDisplay}
        tone={summary.total_pnl_ils >= 0 ? 'up' : 'down'}
        icon={summary.total_pnl_ils >= 0 ? <TrendingUp size={24} /> : <TrendingDown size={24} />}
        popover={
          <div className="summary-popover-inner">
            <p className="summary-popover-lead">Return vs capital</p>
            <ul className="summary-popover-list">
              <li>Net invested capital (deposits − withdrawals): {formatCurrency(invested)}</li>
              <li>Total return (realized + unrealized): {formatCurrency(summary.total_pnl_ils)}</li>
              {pnlPct != null ? (
                <li>Return on invested capital: {summary.total_pnl_ils >= 0 ? '+' : ''}
                {pnlPct}%</li>
              ) : null}
            </ul>
          </div>
        }
      />

      <SummaryCardShell
        title="Day Change"
        value={formatCurrency(summary.day_change_ils)}
        tone={summary.day_change_ils >= 0 ? 'up' : 'down'}
        icon={summary.day_change_ils >= 0 ? <TrendingUp size={24} /> : <TrendingDown size={24} />}
        popover={
          <div className="summary-popover-inner">
            <p className="summary-popover-lead">Largest movers today (by |Δ|)</p>
            <ul className="summary-popover-list">
              {dayContributors.length === 0 ? (
                <li className="subtle">No equity positions.</li>
              ) : (
                dayContributors.map((p) => (
                  <li key={p.ticker}>
                    {p.ticker}: {p.day_change >= 0 ? '+' : ''}
                    {formatCurrency(p.day_change)}
                  </li>
                ))
              )}
            </ul>
          </div>
        }
      />

      <SummaryCardShell
        title="Cash Balance"
        value={formatCurrency(summary.cash_balance_ils)}
        icon={<Wallet size={24} />}
        popover={
          <div className="summary-popover-inner">
            <p className="summary-popover-lead">Cash ledger (₪)</p>
            <ul className="summary-popover-list">
              <li>Total deposited: {formatCurrency(summary.total_deposits_ils)}</li>
              <li>Total withdrawn: {formatCurrency(summary.total_withdrawals_ils)}</li>
              <li>Net cash (ledger balance): {formatCurrency(summary.cash_balance_ils)}</li>
            </ul>
          </div>
        }
      />
    </div>
  );
};

export default SummaryCards;
