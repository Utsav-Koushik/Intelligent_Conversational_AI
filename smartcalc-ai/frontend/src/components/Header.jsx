import React from 'react'
import { Bell, ShieldCheck, RefreshCw } from 'lucide-react'
import { useSelector } from 'react-redux'

export default function Header() {
  const user = useSelector((state) => state.auth.user)

  return (
    <header className="glass-panel w-full py-4 px-8 flex items-center justify-between border-b border-white/5 bg-slate-900/30">
      <div>
        <h2 className="text-xl font-bold text-gray-100">Control Deck</h2>
        <p className="text-xs text-gray-500">Live operational environment for secure math calculations</p>
      </div>

      <div className="flex items-center gap-6">
        {/* Core status info */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-green-500/10 border border-green-500/20 text-green-400 font-semibold text-xs shadow-sm shadow-green-500/5">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>DRF API SECURE</span>
        </div>

        {/* Action icons */}
        <div className="flex items-center gap-3">
          <button className="p-2.5 rounded-xl bg-white/5 border border-white/5 hover:bg-white/10 transition-all text-gray-400 hover:text-white">
            <RefreshCw className="w-4 h-4" />
          </button>
          <button className="p-2.5 rounded-xl bg-white/5 border border-white/5 hover:bg-white/10 transition-all text-gray-400 hover:text-white relative">
            <Bell className="w-4 h-4" />
            <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-blue-500 ring-2 ring-[#090d16]" />
          </button>
        </div>
      </div>
    </header>
  )
}
