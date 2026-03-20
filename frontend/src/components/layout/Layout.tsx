import React from 'react';
import Sidebar from './Sidebar';

interface LayoutProps {
  children: React.ReactNode;
  currentView: string;
  onViewChange: (view: string) => void;
  onRefresh?: () => void;
}

const Layout: React.FC<LayoutProps> = ({ children, currentView, onViewChange, onRefresh }) => {
  return (
    <div className="app-container">
      <Sidebar currentView={currentView} onViewChange={onViewChange} onRefresh={onRefresh} />
      <main className="main-content">
        <header className="top-header">
          <h1>{currentView.charAt(0).toUpperCase() + currentView.slice(1)}</h1>
        </header>
        <div className="content-scroll-area">
          {children}
        </div>
      </main>
    </div>
  );
};

export default Layout;
