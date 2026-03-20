import { useState, useCallback } from 'react'
import Layout from './components/layout/Layout'
import Dashboard from './components/dashboard/Dashboard'
import TransactionList from './components/transactions/TransactionList'

function App() {
  const [currentView, setCurrentView] = useState('dashboard')
  const [refreshKey, setRefreshKey] = useState(0)

  const handleRefresh = useCallback(() => {
    setRefreshKey(prev => prev + 1)
  }, [])

  return (
    <Layout 
      currentView={currentView} 
      onViewChange={setCurrentView}
      onRefresh={handleRefresh}
    >
      {currentView === 'dashboard' ? (
        <Dashboard key={`dash-${refreshKey}`} />
      ) : (
        <TransactionList key={`list-${refreshKey}`} />
      )}
    </Layout>
  )
}

export default App
