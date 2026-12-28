import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Ask from './pages/Ask'
import Dashboard from './pages/Dashboard'
import Documents from './pages/Documents'
import Lendings from './pages/Lendings'
import Transactions from './pages/Transactions'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="transactions" element={<Transactions />} />
          <Route path="lendings" element={<Lendings />} />
          <Route path="documents" element={<Documents />} />
          <Route path="ask" element={<Ask />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}