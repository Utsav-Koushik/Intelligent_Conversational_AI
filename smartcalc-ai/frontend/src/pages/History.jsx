import React, { useState, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchHistory, clearHistory, deleteHistoryItem } from '../store/calcSlice'
import { Download, Printer, Trash2, Search, Filter, RefreshCw, ChevronLeft, ChevronRight } from 'lucide-react'

export default function History() {
  const dispatch = useDispatch()
  const { history, loading, error } = useSelector((state) => state.calc)

  // Search & Filtering States
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedMode, setSelectedMode] = useState('all')
  const [selectedSentiment, setSelectedSentiment] = useState('all')

  // Pagination States
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 10

  useEffect(() => {
    dispatch(fetchHistory())
  }, [dispatch])

  // Filter and search history
  const filteredHistory = history.filter((item) => {
    const matchesSearch =
      item.expression?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.result?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (item.raw_input && item.raw_input.toLowerCase().includes(searchTerm.toLowerCase()))

    const matchesMode = selectedMode === 'all' || item.mode === selectedMode
    const matchesSentiment = selectedSentiment === 'all' || (item.sentiment || 'neutral') === selectedSentiment

    return matchesSearch && matchesMode && matchesSentiment
  })

  // Pagination computation
  const totalPages = Math.ceil(filteredHistory.length / itemsPerPage)
  const indexOfLastItem = currentPage * itemsPerPage
  const indexOfFirstItem = indexOfLastItem - itemsPerPage
  const currentItems = filteredHistory.slice(indexOfFirstItem, indexOfLastItem)

  const handlePageChange = (pageNumber) => {
    if (pageNumber >= 1 && pageNumber <= totalPages) {
      setCurrentPage(pageNumber)
    }
  }

  // Export to CSV
  const handleExportCSV = () => {
    if (filteredHistory.length === 0) return

    const headers = ['ID', 'Expression', 'Result', 'Mode', 'Raw Input', 'Resonance', 'Timestamp']
    const rows = filteredHistory.map((item) => [
      item.id,
      `"${item.expression}"`,
      `"${item.result}"`,
      item.mode,
      `"${item.raw_input || ''}"`,
      item.sentiment || 'neutral',
      new Date(item.created_at).toISOString()
    ])

    const csvContent =
      'data:text/csv;charset=utf-8,' +
      [headers.join(','), ...rows.map((e) => e.join(','))].join('\n')

    const encodedUri = encodeURI(csvContent)
    const link = document.createElement('a')
    link.setAttribute('href', encodedUri)
    link.setAttribute('download', `smartcalc_history_${Date.now()}.csv`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  // Print function
  const handlePrint = () => {
    window.print()
  }

  // Handle clear logs
  const handleClearHistory = () => {
    if (window.confirm('Are you sure you want to purge all calculation logs from the system?')) {
      dispatch(clearHistory())
    }
  }

  // Handle single deletion
  const handleDeleteItem = (id) => {
    dispatch(deleteHistoryItem(id))
  }

  return (
    <div className="flex flex-col gap-6 print:p-0">
      {/* Page Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/5 pb-5 print:hidden">
        <div>
          <h1 className="text-2xl font-black text-white tracking-wide bg-gradient-to-r from-white to-purple-400 bg-clip-text text-transparent">
            TRANSACTION LOGS
          </h1>
          <p className="text-xs text-gray-500 font-semibold mt-1">
            Historical audit log of all mathematical computations and neural speech queries.
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-3">
          <button
            onClick={() => dispatch(fetchHistory())}
            disabled={loading}
            className="p-2.5 rounded-xl bg-white/5 border border-white/5 text-gray-400 hover:text-white transition-all hover:bg-white/10"
            title="Refresh logs"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
          <button
            onClick={handlePrint}
            disabled={filteredHistory.length === 0}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white/5 border border-white/5 text-gray-300 hover:text-white font-semibold text-xs transition-all hover:bg-white/10"
          >
            <Printer className="w-4 h-4 text-purple-400" />
            <span>Print Report</span>
          </button>
          <button
            onClick={handleExportCSV}
            disabled={filteredHistory.length === 0}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white/5 border border-white/5 text-gray-300 hover:text-white font-semibold text-xs transition-all hover:bg-white/10"
          >
            <Download className="w-4 h-4 text-blue-400" />
            <span>Export CSV</span>
          </button>
          <button
            onClick={handleClearHistory}
            disabled={history.length === 0}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 hover:text-white hover:bg-red-600 font-semibold text-xs transition-all"
          >
            <Trash2 className="w-4 h-4" />
            <span>Purge Logs</span>
          </button>
        </div>
      </div>

      {/* Filter and Search Panel */}
      <div className="glass-panel p-5 rounded-2xl bg-slate-900/25 border-white/5 flex flex-col md:flex-row gap-4 items-center justify-between print:hidden">
        <div className="relative w-full md:max-w-md">
          <Search className="absolute left-3.5 top-3 w-4 h-4 text-gray-500" />
          <input
            type="text"
            placeholder="Search computations, equations or outputs..."
            value={searchTerm}
            onChange={(e) => {
              setSearchTerm(e.target.value)
              setCurrentPage(1)
            }}
            className="w-full pl-10 pr-4 py-2 bg-black/45 border border-white/5 rounded-xl focus:outline-none focus:border-blue-500 text-sm text-gray-200"
          />
        </div>

        <div className="flex flex-wrap items-center gap-4 w-full md:w-auto">
          <div className="flex items-center gap-2 w-full sm:w-auto">
            <Filter className="w-3.5 h-3.5 text-gray-500" />
            <select
              value={selectedMode}
              onChange={(e) => {
                setSelectedMode(e.target.value)
                setCurrentPage(1)
              }}
              className="bg-black/35 border border-white/5 rounded-xl px-3 py-2 text-xs text-gray-300 focus:outline-none w-full sm:w-auto"
            >
              <option value="all">All Modes</option>
              <option value="basic">Standard</option>
              <option value="scientific">Scientific</option>
              <option value="loan">Financial Loan</option>
              <option value="bmi">BMI</option>
              <option value="converter">Converter</option>
              <option value="ai">AI Parser</option>
              <option value="percentage">Percentage</option>
            </select>
          </div>

          <div className="flex items-center gap-2 w-full sm:w-auto">
            <select
              value={selectedSentiment}
              onChange={(e) => {
                setSelectedSentiment(e.target.value)
                setCurrentPage(1)
              }}
              className="bg-black/35 border border-white/5 rounded-xl px-3 py-2 text-xs text-gray-300 focus:outline-none w-full sm:w-auto"
            >
              <option value="all">All Resonance</option>
              <option value="neutral">Neutral</option>
              <option value="positive">Positive</option>
              <option value="negative">Negative</option>
            </select>
          </div>
        </div>
      </div>

      {/* Main Table Panel */}
      <div className="glass-panel rounded-2xl bg-slate-900/25 border-white/5 overflow-hidden">
        {error && (
          <div className="p-4 bg-red-500/10 border-b border-red-500/20 text-red-400 text-xs font-semibold print:hidden">
            {error}
          </div>
        )}

        <div className="overflow-x-auto w-full">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-white/5 text-gray-500 text-xs font-bold uppercase tracking-wider bg-black/10">
                <th className="py-4 px-6">Equation Expression</th>
                <th className="py-4 px-6">Result Output</th>
                <th className="py-4 px-6">Operational Mode</th>
                <th className="py-4 px-6">Resonance</th>
                <th className="py-4 px-6">Timestamp</th>
                <th className="py-4 px-6 text-right print:hidden">Action</th>
              </tr>
            </thead>
            <tbody>
              {currentItems.length > 0 ? (
                currentItems.map((row) => (
                  <tr
                    key={row.id}
                    className="border-b border-white/5 hover:bg-white/5 text-sm text-gray-300 transition-colors"
                  >
                    <td className="py-4 px-6">
                      <div className="font-mono font-bold text-gray-100">{row.expression}</div>
                      {row.raw_input && (
                        <div className="text-[11px] text-gray-500 italic mt-0.5">"{row.raw_input}"</div>
                      )}
                    </td>
                    <td className="py-4 px-6 font-mono text-purple-400 font-bold">{row.result}</td>
                    <td className="py-4 px-6">
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/10 border border-blue-500/20 text-blue-400 uppercase">
                        {row.mode}
                      </span>
                    </td>
                    <td className="py-4 px-6">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                          row.sentiment === 'positive'
                            ? 'bg-green-500/10 text-green-400 border border-green-500/20'
                            : row.sentiment === 'negative'
                            ? 'bg-orange-500/10 text-orange-400 border border-orange-500/20'
                            : 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                        }`}
                      >
                        {row.sentiment || 'neutral'}
                      </span>
                    </td>
                    <td className="py-4 px-6 text-xs text-gray-500">
                      {new Date(row.created_at).toLocaleString()}
                    </td>
                    <td className="py-4 px-6 text-right print:hidden">
                      <button
                        onClick={() => handleDeleteItem(row.id)}
                        className="p-2 text-gray-500 hover:text-red-400 transition-all rounded-lg hover:bg-red-500/10"
                        title="Delete log"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="py-12 text-center text-sm text-gray-600 italic">
                    No matching transactions found in database logs.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Footer */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between border-t border-white/5 px-6 py-4 print:hidden">
            <span className="text-xs text-gray-500">
              Showing <span className="font-semibold text-gray-300">{indexOfFirstItem + 1}</span> to{' '}
              <span className="font-semibold text-gray-300">
                {Math.min(indexOfLastItem, filteredHistory.length)}
              </span>{' '}
              of <span className="font-semibold text-gray-300">{filteredHistory.length}</span> transaction logs
            </span>

            <div className="flex items-center gap-2">
              <button
                onClick={() => handlePageChange(currentPage - 1)}
                disabled={currentPage === 1}
                className="p-1.5 rounded-lg bg-white/5 border border-white/5 text-gray-400 hover:text-white disabled:opacity-50 transition-all hover:bg-white/10"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>

              {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => (
                <button
                  key={page}
                  onClick={() => handlePageChange(page)}
                  className={`w-7 h-7 text-xs font-bold rounded-lg border transition-all ${
                    currentPage === page
                      ? 'bg-blue-600 border-blue-500 text-white shadow-md'
                      : 'bg-white/5 border-white/5 text-gray-400 hover:text-white hover:bg-white/10'
                  }`}
                >
                  {page}
                </button>
              ))}

              <button
                onClick={() => handlePageChange(currentPage + 1)}
                disabled={currentPage === totalPages}
                className="p-1.5 rounded-lg bg-white/5 border border-white/5 text-gray-400 hover:text-white disabled:opacity-50 transition-all hover:bg-white/10"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
