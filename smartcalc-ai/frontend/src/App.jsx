import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useSelector } from 'react-redux'

import Sidebar from './components/Sidebar'
import Header from './components/Header'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Calculator from './pages/Calculator'
import SavedFormulas from './pages/SavedFormulas'
import History from './pages/History'

// Higher-Order Component to protect dashboard routes
function ProtectedRoute({ children }) {
  const token = useSelector((state) => state.auth.token)
  return token ? children : <Navigate to="/login" replace />
}

export default function App() {
  const token = useSelector((state) => state.auth.token)

  return (
    <BrowserRouter>
      <div className="flex bg-[#090d16] text-[#e5e7eb] min-h-screen font-sans">
        {token && <Sidebar />}
        
        <div className="flex-grow flex flex-col min-w-0">
          {token && <Header />}
          
          <main className="flex-grow p-8 overflow-y-auto max-h-[calc(100vh-80px)]">
            <Routes>
              {/* Public Auth routes */}
              <Route path="/login" element={!token ? <Login /> : <Navigate to="/" replace />} />
              <Route path="/register" element={!token ? <Register /> : <Navigate to="/" replace />} />

              {/* Private operational routes */}
              <Route path="/" element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              } />
              <Route path="/calculator" element={
                <ProtectedRoute>
                  <Calculator />
                </ProtectedRoute>
              } />
              <Route path="/formulas" element={
                <ProtectedRoute>
                  <SavedFormulas />
                </ProtectedRoute>
              } />
              <Route path="/history" element={
                <ProtectedRoute>
                  <History />
                </ProtectedRoute>
              } />

              {/* Fallback route */}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
        </div>
      </div>
    </BrowserRouter>
  )
}
