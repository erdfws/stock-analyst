import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom'
import { TrendingUp, Wallet, Globe, Lightbulb, Settings as SettingsIcon } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Market from './pages/Market'
import Analysis from './pages/Analysis'
import DeepAnalysis from './pages/DeepAnalysis'
import Settings from './pages/Settings'
import './App.css'

function App() {
  return (
    <Router>
      <div className="app">
        <nav className="sidebar">
          <div className="logo">
            <TrendingUp className="logo-icon" size={24} strokeWidth={2} />
            <span className="logo-text">Analyst</span>
          </div>
          <ul className="nav-links">
            <li>
              <NavLink to="/" className={({ isActive }) => isActive ? 'active' : ''}>
                <Wallet className="nav-icon" size={20} strokeWidth={1.5} />
                <span>我的投资</span>
              </NavLink>
            </li>
            <li>
              <NavLink to="/market" className={({ isActive }) => isActive ? 'active' : ''}>
                <Globe className="nav-icon" size={20} strokeWidth={1.5} />
                <span>大盘行情</span>
              </NavLink>
            </li>
            <li>
              <NavLink to="/analysis" className={({ isActive }) => isActive ? 'active' : ''}>
                <Lightbulb className="nav-icon" size={20} strokeWidth={1.5} />
                <span>买卖建议</span>
              </NavLink>
            </li>
            <li>
              <NavLink to="/settings" className={({ isActive }) => isActive ? 'active' : ''}>
                <SettingsIcon className="nav-icon" size={20} strokeWidth={1.5} />
                <span>设置</span>
              </NavLink>
            </li>
          </ul>
        </nav>
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/market" element={<Market />} />
            <Route path="/analysis" element={<Analysis />} />
            <Route path="/analysis/:code" element={<Analysis />} />
            <Route path="/deep-analysis/:code" element={<DeepAnalysis />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App

