import React from 'react';
import { LayoutDashboard, ScrollText } from 'lucide-react';
import TransactionModal from '../shared/TransactionModal';

interface SidebarProps {
  currentView: string;
  onViewChange: (view: string) => void;
  onRefresh?: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ currentView, onViewChange, onRefresh }) => {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h2>Portfolio</h2>
      </div>
      
      <div className="sidebar-actions">
        <TransactionModal onSuccess={() => onRefresh && onRefresh()} />
      </div>

      <nav className="sidebar-nav">
        <button 
          className={`nav-item ${currentView === 'dashboard' ? 'active' : ''}`}
          onClick={() => onViewChange('dashboard')}
        >
          <LayoutDashboard size={20} />
          <span>Dashboard</span>
        </button>
        <button 
          className={`nav-item ${currentView === 'transactions' ? 'active' : ''}`}
          onClick={() => onViewChange('transactions')}
        >
          <ScrollText size={20} />
          <span>Transactions</span>
        </button>
      </nav>
      <div className="sidebar-footer">
        <span className="version">v1.0.0</span>
      </div>
    </aside>
  );
};

export default Sidebar;
