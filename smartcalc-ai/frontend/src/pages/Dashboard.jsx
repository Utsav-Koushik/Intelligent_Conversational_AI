import React, { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchAnalytics } from '../store/calcSlice'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import { Calculator, BarChart3, Activity, Layers, MessageSquareDashed } from 'lucide-react'

const COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ec4899']

export default function Dashboard() {
  const dispatch = useDispatch()
  const { analytics, loading } = useSelector((state) => state.calc)

  useEffect(() => {
    dispatch(fetchAnalytics())
  }, [dispatch])

  // Process data for charts
  const modeData = analytics?.modes_distribution?.map((item) => ({
    name: item.mode.toUpperCase(),
    Calculations: item.count
  })) || []

  const sentimentData = analytics?.sentiment_distribution?.map((item) => ({
    name: (item.sentiment || 'neutral').toUpperCase(),
    value: item.count
  })) || []

  return (
    <div className="flex flex-col gap-8">
      {/* Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="glass-panel p-6 rounded-2xl flex items-center gap-4 bg-slate-900/35 border-white/5">
          <div className="w-12 h-12 rounded-xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
            <Calculator className="w-6 h-6" />
          </div>
          <div>
            <span className="text-xs text-gray-500 font-bold uppercase tracking-wide">Total Transactions</span>
            <h3 className="text-2xl font-black text-white mt-1">{analytics?.total_calculations ?? 0}</h3>
          </div>
        </div>

        <div className="glass-panel p-6 rounded-2xl flex items-center gap-4 bg-slate-900/35 border-white/5">
          <div className="w-12 h-12 rounded-xl bg-purple-500/10 border border-purple-500/20 flex items-center justify-center text-purple-400">
            <Layers className="w-6 h-6" />
          </div>
          <div>
            <span className="text-xs text-gray-500 font-bold uppercase tracking-wide">Primary Mode</span>
            <h3 className="text-xl font-bold text-white mt-1">
              {analytics?.modes_distribution?.[0]?.mode?.toUpperCase() || 'N/A'}
            </h3>
          </div>
        </div>

        <div className="glass-panel p-6 rounded-2xl flex items-center gap-4 bg-slate-900/35 border-white/5">
          <div className="w-12 h-12 rounded-xl bg-green-500/10 border border-green-500/20 flex items-center justify-center text-green-400">
            <Activity className="w-6 h-6" />
          </div>
          <div>
            <span className="text-xs text-gray-500 font-bold uppercase tracking-wide">Telemetry Health</span>
            <h3 className="text-xl font-bold text-green-400 mt-1">ACTIVE</h3>
          </div>
        </div>
      </div>

      {/* Analytics Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Modes distribution bar chart */}
        <div className="lg:col-span-2 glass-panel p-6 rounded-2xl bg-slate-900/25 border-white/5 flex flex-col gap-4">
          <h3 className="text-sm font-bold text-gray-300 uppercase tracking-wider flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-blue-400" />
            Mode Execution Distribution
          </h3>
          <div className="h-80 w-full mt-4">
            {modeData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={modeData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                  <XAxis dataKey="name" stroke="#9ca3af" fontSize={11} tickLine={false} />
                  <YAxis stroke="#9ca3af" fontSize={11} tickLine={false} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: 'rgba(9, 13, 22, 0.95)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: '10px' }}
                    labelStyle={{ color: '#fff', fontWeight: 'bold' }}
                  />
                  <Bar dataKey="Calculations" fill="url(#barGradient)" radius={[6, 6, 0, 0]}>
                    {modeData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-xs text-gray-600 italic">No operation history found.</div>
            )}
          </div>
        </div>

        {/* Sentiment breakdown pie chart */}
        <div className="glass-panel p-6 rounded-2xl bg-slate-900/25 border-white/5 flex flex-col gap-4">
          <h3 className="text-sm font-bold text-gray-300 uppercase tracking-wider flex items-center gap-2">
            <MessageSquareDashed className="w-4 h-4 text-purple-400" />
            Emotional Resonance Distribution
          </h3>
          <div className="h-80 w-full flex items-center justify-center relative mt-4">
            {sentimentData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={sentimentData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={85}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {sentimentData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip 
                    contentStyle={{ backgroundColor: 'rgba(9, 13, 22, 0.95)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: '10px' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="text-xs text-gray-600 italic">No conversational data captured.</div>
            )}
          </div>
        </div>
      </div>

      {/* Recent Calculations Table */}
      <div className="glass-panel p-6 rounded-2xl bg-slate-900/25 border-white/5 flex flex-col gap-4">
        <h3 className="text-sm font-bold text-gray-300 uppercase tracking-wider">Recent Calculations</h3>
        <div className="overflow-x-auto w-full mt-4">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-white/5 text-gray-500 text-xs font-semibold uppercase tracking-wider">
                <th className="pb-3 px-4">Expression</th>
                <th className="pb-3 px-4">Result</th>
                <th className="pb-3 px-4">Mode</th>
                <th className="pb-3 px-4">Resonance</th>
                <th className="pb-3 px-4">Time</th>
              </tr>
            </thead>
            <tbody>
              {analytics?.recent_activity?.length > 0 ? (
                analytics.recent_activity.map((row) => (
                  <tr key={row.id} className="border-b border-white/5 hover:bg-white/5 text-sm text-gray-300 transition-colors">
                    <td className="py-3 px-4 font-mono font-bold text-gray-100">{row.expression}</td>
                    <td className="py-3 px-4 font-mono text-purple-400 font-bold">{row.result}</td>
                    <td className="py-3 px-4">
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/10 border border-blue-500/20 text-blue-400 uppercase">
                        {row.mode}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                        row.sentiment === 'positive' ? 'bg-green-500/10 text-green-400 border border-green-500/20' :
                        row.sentiment === 'negative' ? 'bg-orange-500/10 text-orange-400 border border-orange-500/20' :
                        'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                      }`}>
                        {row.sentiment || 'neutral'}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-xs text-gray-500">
                      {new Date(row.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="5" className="py-6 text-center text-xs text-gray-600 italic">No calculations recorded yet.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
