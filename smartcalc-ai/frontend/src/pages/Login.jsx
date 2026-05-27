import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'
import { loginUser, clearAuthError } from '../store/authSlice'
import { Cpu, AlertCircle, Loader } from 'lucide-react'

export default function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  
  const dispatch = useDispatch()
  const navigate = useNavigate()
  const { loading, error } = useSelector((state) => state.auth)

  const handleSubmit = (e) => {
    e.preventDefault()
    dispatch(clearAuthError())
    dispatch(loginUser({ username, password })).then((res) => {
      if (!res.error) {
        navigate('/')
      }
    })
  }

  return (
    <div className="min-h-[75vh] flex items-center justify-center relative">
      {/* Background glow effects */}
      <div className="absolute w-[300px] h-[300px] bg-blue-500/10 rounded-full blur-[100px] top-1/2 left-1/3 -translate-y-1/2" />
      <div className="absolute w-[300px] h-[300px] bg-purple-500/10 rounded-full blur-[100px] top-1/2 right-1/3 -translate-y-1/2" />

      <div className="w-full max-w-md glass-panel p-8 rounded-3xl shadow-2xl relative z-10 border border-white/5 bg-slate-950/40">
        <div className="text-center mb-8">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-blue-500 to-purple-500 flex items-center justify-center mx-auto mb-4 shadow-lg shadow-blue-500/25">
            <Cpu className="w-6 h-6 text-white" />
          </div>
          <h2 className="text-2xl font-extrabold bg-gradient-to-r from-white to-purple-300 bg-clip-text text-transparent">Operator Check-In</h2>
          <p className="text-sm text-gray-500 mt-1">Unlock access to SmartCalc AI platform</p>
        </div>

        {error && (
          <div className="mb-6 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm flex items-center gap-3">
            <AlertCircle className="w-5 h-5 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            <label className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Username</label>
            <input 
              type="text" 
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="e.g. utsav057"
              className="w-full px-4 py-3 bg-black/35 border border-white/5 rounded-xl text-white placeholder-gray-600 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all duration-300"
              required 
            />
          </div>

          <div className="flex flex-col gap-2">
            <label className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Security Password</label>
            <input 
              type="password" 
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••••••"
              className="w-full px-4 py-3 bg-black/35 border border-white/5 rounded-xl text-white placeholder-gray-600 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all duration-300"
              required 
            />
          </div>

          <button 
            type="submit" 
            disabled={loading}
            className="w-full py-3 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white font-bold rounded-xl mt-4 shadow-lg shadow-blue-500/15 hover:shadow-blue-500/25 transition-all duration-300 flex items-center justify-center gap-2"
          >
            {loading ? <Loader className="w-5 h-5 animate-spin" /> : "Authenticate Identity"}
          </button>
        </form>

        <p className="text-center text-sm text-gray-500 mt-8">
          First deployment? <Link to="/register" className="text-blue-400 hover:underline">Register console operator</Link>
        </p>
      </div>
    </div>
  )
}
