import React from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import Sidebar from './Sidebar';
import StockSearchBar from './StockSearchBar';

interface LayoutProps {
  onRefresh?: () => void;
}

function titleForPath(pathname: string): string {
  if (pathname.startsWith('/stock/')) return 'Stock';
  if (pathname === '/transactions') return 'Transactions';
  if (pathname === '/favorites') return 'Favorites';
  if (pathname === '/watchlist') return 'Watchlist';
  return 'Dashboard';
}

const Layout: React.FC<LayoutProps> = ({ onRefresh }) => {
  const location = useLocation();
  const title = titleForPath(location.pathname);

  return (
    <div className="app-container">
      <Sidebar onRefresh={onRefresh} />
      <main className="main-content">
        <header className="top-header">
          <div className="top-header-row">
            <h1>{title}</h1>
            <StockSearchBar />
          </div>
        </header>
        <div className="content-scroll-area">
          <Outlet />
        </div>
      </main>
    </div>
  );
};

export default Layout;
