import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, ScrollText, Star, Bookmark } from 'lucide-react';
import BuySellModal from '../shared/BuySellModal';
import DepositWithdrawModal from '../shared/DepositWithdrawModal';

interface SidebarProps {
  onRefresh?: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ onRefresh }) => {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h2>Portfolio</h2>
        <p className="sidebar-tagline">Personal tracker</p>
      </div>

      <div className="sidebar-actions">
        <BuySellModal onSuccess={() => onRefresh && onRefresh()} />
        <DepositWithdrawModal onSuccess={() => onRefresh && onRefresh()} />
      </div>

      <nav className="sidebar-nav">
        <NavLink to="/" end className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <LayoutDashboard size={20} />
          <span>Dashboard</span>
        </NavLink>
        <NavLink
          to="/transactions"
          className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
        >
          <ScrollText size={20} />
          <span>Transactions</span>
        </NavLink>
        <NavLink to="/favorites" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <Star size={20} />
          <span>Favorites</span>
        </NavLink>
        <NavLink to="/watchlist" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <Bookmark size={20} />
          <span>Watchlist</span>
        </NavLink>
      </nav>
      <div className="sidebar-footer">
        <span className="version">v1.1.0</span>
      </div>
    </aside>
  );
};

export default Sidebar;
