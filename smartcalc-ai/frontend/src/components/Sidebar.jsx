import React from 'react'
import { NavLink } from 'react-router-dom'
import { LayoutDashboard, Calculator, History, Bookmark, LogOut, Cpu } from 'lucide-react'
import { useDispatch, useSelector } from 'react-redux'
import { logoutUser } from '../store/authSlice'

export default function Sidebar() {
  const dispatch = useDispatch()
  const user = useSelector((state) => state.auth.user)

  const activeStyle = "flex items-center gap-3 px-4 py-3 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 text-white font-medium shadow-md shadow-blue-500/10 transition-all duration-300"
  const inactiveStyle = "flex items-center gap-3 px-4 py-3 rounded-xl text-gray-400 hover:text-white hover:bg-white/5 transition-all duration-300"

  return (
    <aside className="w-64 h-screen glass-panel flex flex-col justify-between py-6 px-4 shrink-0">
      <div className="flex flex-col gap-8">
        {/* Brand Logo */}
        <div className="flex items-center gap-3 px-2">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-500 to-purple-500 flex items-center justify-center shadow-lg shadow-blue-500/20">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="font-extrabold text-lg bg-gradient-to-r from-white to-purple-400 bg-clip-text text-transparent">SmartCalc AI</h1>
            <span className="text-[10px] text-gray-500 font-semibold tracking-wider uppercase">Enterprise v1.0</span>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex flex-col gap-2">
          <NavLink to="/" className={({ isActive }) => isActive ? activeStyle : inactiveStyle}>
            <LayoutDashboard className="w-5 h-5" />
            <span>Dashboard Matrix</span>
          </NavLink>
          <NavLink to="/calculator" className={({ isActive }) => isActive ? activeStyle : inactiveStyle}>
            <Calculator className="w-5 h-5" />
            <span>Multi-Mode Core</span>
          </NavLink>
          <NavLink to="/formulas" className={({ isActive }) => isActive ? activeStyle : inactiveStyle}>
            <Bookmark className="w-5 h-5" />
            <span>Saved Formulas</span>
          </NavLink>
          <NavLink to="/history" className={({ isActive }) => isActive ? activeStyle : inactiveStyle}>
            <History className="w-5 h-5" />
            <span>Calculations Log</span>
          </NavLink>
        </nav>
      </div>

      {/* Operator & Exit */}
      <div className="flex flex-col gap-4 border-t border-white/5 pt-4">
        <div className="flex items-center gap-3 px-2">
          <div className="w-10 h-10 rounded-full bg-purple-500/10 border border-purple-500/20 flex items-center justify-center text-lg font-bold text-purple-400">
            {user?.username?.[0]?.toUpperCase() || 'O'}
          </div>
          <div className="overflow-hidden">
            <h4 className="font-bold text-sm text-gray-200 truncate">{user?.username || 'Operator'}</h4>
            <span className="text-[11px] text-gray-500 block truncate">{user?.email || 'admin@smartcalc.ai'}</span>
          </div>
        </div>

        <button 
          onClick={() => dispatch(logoutUser())}
          className="flex items-center gap-3 px-4 py-3 rounded-xl text-red-400 hover:text-white hover:bg-red-500/10 w-full text-left transition-all duration-300"
        >
          <LogOut className="w-5 h-5" />
          <span className="font-semibold text-sm">Suspend Session</span>
        </button>
      </div>
    </aside>
  )
}
