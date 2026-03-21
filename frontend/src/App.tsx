import { useState, useCallback } from 'react';
import { Routes, Route } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Dashboard from './components/dashboard/Dashboard';
import TransactionList from './components/transactions/TransactionList';
import FavoritesPage from './components/lists/FavoritesPage';
import WatchlistPage from './components/lists/WatchlistPage';
import StockDetailPage from './components/stock/StockDetailPage';

function App() {
  const [refreshKey, setRefreshKey] = useState(0);
  const handleRefresh = useCallback(() => {
    setRefreshKey((prev) => prev + 1);
  }, []);

  return (
    <Routes>
      <Route path="/" element={<Layout onRefresh={handleRefresh} />}>
        <Route index element={<Dashboard key={`dash-${refreshKey}`} />} />
        <Route path="transactions" element={<TransactionList key={`list-${refreshKey}`} />} />
        <Route path="favorites" element={<FavoritesPage key={`fav-${refreshKey}`} />} />
        <Route path="watchlist" element={<WatchlistPage key={`wl-${refreshKey}`} />} />
        <Route path="stock/:ticker" element={<StockDetailPage />} />
      </Route>
    </Routes>
  );
}

export default App;
