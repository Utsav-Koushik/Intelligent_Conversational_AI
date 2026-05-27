import React, { useState, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { executeCalculation, executeAICalculation } from '../store/calcSlice'
import { Mic, ArrowRightLeft, Sparkles, HelpCircle, Loader2 } from 'lucide-react'

export default function Calculator() {
  const dispatch = useDispatch()
  const { currentCalculation, loading, error } = useSelector((state) => state.calc)

  // Configuration states
  const [mode, setMode] = useState('basic') // basic, scientific, loan, bmi, converter, ai
  const [display, setDisplay] = useState('')
  const [sentiment, setSentiment] = useState('neutral')

  // Financial EMI states
  const [principal, setPrincipal] = useState('')
  const [rate, setRate] = useState('')
  const [months, setMonths] = useState('')

  // BMI states
  const [weight, setWeight] = useState('')
  const [height, setHeight] = useState('')

  // Converter states
  const [convVal, setConvVal] = useState('')
  const [fromUnit, setFromUnit] = useState('f')
  const [toUnit, setToUnit] = useState('c')

  // AI states
  const [query, setQuery] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  let recognition = null

  // Setup Web Speech Recognition
  if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition
    recognition = new SpeechRec()
    recognition.continuous = false
    recognition.lang = 'en-US'

    recognition.onstart = () => setIsRecording(true)
    recognition.onresult = (event) => {
      const text = event.results[0][0].transcript
      setQuery(text)
    }
    recognition.onend = () => setIsRecording(false)
  }

  const toggleRecording = () => {
    if (!recognition) return
    if (isRecording) {
      recognition.stop()
    } else {
      recognition.start()
    }
  }

  // Keypad button click handler
  const handleKeyClick = (val) => {
    if (val === 'C') {
      setDisplay('')
    } else if (val === '=') {
      triggerEvaluation(display)
    } else {
      setDisplay((prev) => prev + val)
    }
  }

  // Evaluate Basic/Scientific expressions
  const triggerEvaluation = (expr) => {
    if (!expr) return
    dispatch(executeCalculation({
      mode: mode === 'scientific' ? 'scientific' : 'basic',
      expression: expr,
      sentiment
    })).then((res) => {
      if (!res.error && res.payload?.result) {
        setDisplay(res.payload.result)
      }
    })
  }

  // Evaluate Loan EMI
  const handleLoanSubmit = (e) => {
    e.preventDefault()
    dispatch(executeCalculation({
      mode: 'loan',
      expression: `EMI calculation P=${principal}, R=${rate}%, N=${months}`,
      principal,
      rate,
      months,
      sentiment
    }))
  }

  // Evaluate BMI
  const handleBmiSubmit = (e) => {
    e.preventDefault()
    dispatch(executeCalculation({
      mode: 'bmi',
      expression: `BMI calculation W=${weight}kg, H=${height}m`,
      weight,
      height,
      sentiment
    }))
  }

  // Evaluate conversions
  const handleConvertSubmit = (e) => {
    e.preventDefault()
    dispatch(executeCalculation({
      mode: 'converter',
      expression: `Convert ${convVal} ${fromUnit} to ${toUnit}`,
      value: convVal,
      from_unit: fromUnit,
      to_unit: toUnit,
      sentiment
    }))
  }

  // Evaluate AI sentences
  const handleAISubmit = (e) => {
    e.preventDefault()
    if (!query) return
    dispatch(executeAICalculation({ query, sentiment })).then((res) => {
      if (!res.error && res.payload?.result) {
        setQuery('')
      }
    })
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
      {/* Mode Selector Panel */}
      <div className="glass-panel p-6 rounded-3xl bg-slate-900/25 border-white/5 flex flex-col gap-3 h-fit">
        <h3 className="text-xs text-gray-500 font-bold uppercase tracking-wider mb-2 px-2">Operational Mode</h3>
        
        {[
          { id: 'basic', label: 'Standard Calculator', icon: '🔢' },
          { id: 'scientific', label: 'Scientific Matrix', icon: '📐' },
          { id: 'loan', label: 'Financial Loan EMI', icon: '🏦' },
          { id: 'bmi', label: 'BMI Diagnostics', icon: '⚖️' },
          { id: 'converter', label: 'Metric Converter', icon: '🔄' },
          { id: 'ai', label: 'AI Natural Parser', icon: '✨' },
        ].map((m) => (
          <button
            key={m.id}
            onClick={() => { setMode(m.id); setDisplay(''); }}
            className={`w-full flex items-center gap-3 px-4 py-3.5 rounded-xl border text-sm font-semibold transition-all duration-300 ${
              mode === m.id 
                ? 'bg-blue-600 border-blue-500 text-white shadow-lg shadow-blue-500/15' 
                : 'bg-black/20 border-white/5 text-gray-400 hover:text-white hover:bg-white/5'
            }`}
          >
            <span>{m.icon}</span>
            <span>{m.label}</span>
          </button>
        ))}
      </div>

      {/* Main Action Workstation */}
      <div className="lg:col-span-2 flex flex-col gap-6">
        {/* Core Calculation Workstation card */}
        <div className="glass-panel p-8 rounded-3xl bg-slate-900/35 border-white/5 flex flex-col gap-6 min-h-[480px] justify-between relative">
          
          {/* Workstation title */}
          <div className="flex justify-between items-center border-b border-white/5 pb-4">
            <h2 className="text-lg font-bold text-gray-100 uppercase tracking-wide">
              {mode.toUpperCase()} CONSOLE
            </h2>
            <div className="flex items-center gap-3">
              <label className="text-xs text-gray-500 font-semibold uppercase">Resonance:</label>
              <select 
                value={sentiment}
                onChange={(e) => setSentiment(e.target.value)}
                className="bg-black/30 border border-white/5 rounded-lg px-2 py-1 text-xs text-gray-300 focus:outline-none"
              >
                <option value="neutral">Neutral</option>
                <option value="positive">Positive (Energetic)</option>
                <option value="negative">Negative (Down)</option>
              </select>
            </div>
          </div>

          {/* Calculator Layout Renderer */}
          <div className="flex-grow flex flex-col justify-center mt-4">
            {error && (
              <div className="p-3 mb-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs">
                {error}
              </div>
            )}

            {/* A. Basic / Scientific Modes */}
            {(mode === 'basic' || mode === 'scientific') && (
              <div className="flex flex-col gap-4 max-w-sm mx-auto w-full">
                <input 
                  type="text" 
                  value={display}
                  onChange={(e) => setDisplay(e.target.value)}
                  placeholder="0"
                  className="w-full text-right bg-black/45 border border-white/5 rounded-2xl p-4 text-2xl font-mono font-bold text-white shadow-inner focus:outline-none focus:border-blue-500"
                />
                
                {/* Standard grid buttons */}
                <div className="grid grid-cols-4 gap-3 mt-2">
                  {['C', '(', ')', '/'].map(btn => (
                    <button key={btn} onClick={() => handleKeyClick(btn)} className="py-3 bg-white/5 hover:bg-white/10 rounded-xl font-bold text-gray-300 transition-all">{btn}</button>
                  ))}
                  {['7', '8', '9', '*'].map(btn => (
                    <button key={btn} onClick={() => handleKeyClick(btn)} className="py-3 bg-white/5 hover:bg-white/10 rounded-xl font-bold text-gray-300 transition-all">{btn}</button>
                  ))}
                  {['4', '5', '6', '-'].map(btn => (
                    <button key={btn} onClick={() => handleKeyClick(btn)} className="py-3 bg-white/5 hover:bg-white/10 rounded-xl font-bold text-gray-300 transition-all">{btn}</button>
                  ))}
                  {['1', '2', '3', '+'].map(btn => (
                    <button key={btn} onClick={() => handleKeyClick(btn)} className="py-3 bg-white/5 hover:bg-white/10 rounded-xl font-bold text-gray-300 transition-all">{btn}</button>
                  ))}
                  {['0', '.', 'abs', '='].map(btn => (
                    <button 
                      key={btn} 
                      onClick={() => handleKeyClick(btn)} 
                      className={`py-3 rounded-xl font-bold transition-all ${
                        btn === '=' ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white hover:brightness-110' : 'bg-white/5 text-gray-300 hover:bg-white/10'
                      }`}
                    >
                      {btn}
                    </button>
                  ))}
                </div>

                {/* Additional Scientific Modifier keys */}
                {mode === 'scientific' && (
                  <div className="grid grid-cols-4 gap-3 mt-1 border-t border-white/5 pt-3">
                    {['sin', 'cos', 'tan', 'sqrt'].map(func => (
                      <button key={func} onClick={() => setDisplay((prev) => prev + `${func}(`)} className="py-2.5 bg-purple-500/10 hover:bg-purple-500/20 text-purple-400 rounded-xl text-xs font-bold transition-all">{func}</button>
                    ))}
                    {['log', 'log10', 'pi', 'e'].map(func => (
                      <button key={func} onClick={() => setDisplay((prev) => prev + (func === 'pi' || func === 'e' ? func : `${func}(`))} className="py-2.5 bg-purple-500/10 hover:bg-purple-500/20 text-purple-400 rounded-xl text-xs font-bold transition-all">{func}</button>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* B. Financial EMI Mode */}
            {mode === 'loan' && (
              <form onSubmit={handleLoanSubmit} className="flex flex-col gap-4 max-w-sm mx-auto w-full">
                <div className="flex flex-col gap-1.5">
                  <label className="text-xs text-gray-500 font-semibold uppercase">Principal Amount ($)</label>
                  <input type="number" value={principal} onChange={(e) => setPrincipal(e.target.value)} placeholder="100000" className="w-full px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none" required />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="text-xs text-gray-500 font-semibold uppercase">Annual Interest Rate (%)</label>
                  <input type="number" step="0.1" value={rate} onChange={(e) => setRate(e.target.value)} placeholder="7.5" className="w-full px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none" required />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="text-xs text-gray-500 font-semibold uppercase">Duration (Months)</label>
                  <input type="number" value={months} onChange={(e) => setMonths(e.target.value)} placeholder="120" className="w-full px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none" required />
                </div>
                <button type="submit" disabled={loading} className="py-3 bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-xl shadow-lg mt-2">
                  {loading ? "Calculating..." : "Compute Monthly EMI"}
                </button>
              </form>
            )}

            {/* C. BMI Mode */}
            {mode === 'bmi' && (
              <form onSubmit={handleBmiSubmit} className="flex flex-col gap-4 max-w-sm mx-auto w-full">
                <div className="flex flex-col gap-1.5">
                  <label className="text-xs text-gray-500 font-semibold uppercase">Weight (Kilograms)</label>
                  <input type="number" value={weight} onChange={(e) => setWeight(e.target.value)} placeholder="70" className="w-full px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none" required />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="text-xs text-gray-500 font-semibold uppercase">Height (Meters)</label>
                  <input type="number" step="0.01" value={height} onChange={(e) => setHeight(e.target.value)} placeholder="1.75" className="w-full px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none" required />
                </div>
                <button type="submit" disabled={loading} className="py-3 bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-xl shadow-lg mt-2">
                  {loading ? "Calculating..." : "Compute BMI"}
                </button>
              </form>
            )}

            {/* D. Converter Mode */}
            {mode === 'converter' && (
              <form onSubmit={handleConvertSubmit} className="flex flex-col gap-4 max-w-sm mx-auto w-full">
                <div className="flex flex-col gap-1.5">
                  <label className="text-xs text-gray-500 font-semibold uppercase">Value</label>
                  <input type="number" step="any" value={convVal} onChange={(e) => setConvVal(e.target.value)} placeholder="100" className="w-full px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none" required />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="flex flex-col gap-1.5">
                    <label className="text-xs text-gray-500 font-semibold uppercase">From Unit</label>
                    <select value={fromUnit} onChange={(e) => setFromUnit(e.target.value)} className="px-3 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none">
                      <option value="f">Fahrenheit (°F)</option>
                      <option value="c">Celsius (°C)</option>
                      <option value="km">Kilometers (km)</option>
                      <option value="miles">Miles (mi)</option>
                      <option value="kg">Kilograms (kg)</option>
                      <option value="lbs">Pounds (lbs)</option>
                    </select>
                  </div>
                  <div className="flex flex-col gap-1.5">
                    <label className="text-xs text-gray-500 font-semibold uppercase">To Unit</label>
                    <select value={toUnit} onChange={(e) => setToUnit(e.target.value)} className="px-3 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none">
                      <option value="c">Celsius (°C)</option>
                      <option value="f">Fahrenheit (°F)</option>
                      <option value="miles">Miles (mi)</option>
                      <option value="km">Kilometers (km)</option>
                      <option value="lbs">Pounds (lbs)</option>
                      <option value="kg">Kilograms (kg)</option>
                    </select>
                  </div>
                </div>
                <button type="submit" disabled={loading} className="py-3 bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-xl shadow-lg mt-2">
                  {loading ? "Converting..." : "Convert Units"}
                </button>
              </form>
            )}

            {/* E. AI Natural text/Voice mode */}
            {mode === 'ai' && (
              <form onSubmit={handleAISubmit} className="flex flex-col gap-4 max-w-lg mx-auto w-full">
                <div className="flex flex-col gap-1.5">
                  <label className="text-xs text-gray-500 font-semibold uppercase flex justify-between">
                    <span>Describe calculation in plain language</span>
                    {recognition && (
                      <button 
                        type="button" 
                        onClick={toggleRecording} 
                        className={`flex items-center gap-1 text-[10px] font-bold px-2 py-0.5 rounded-full border transition-all ${
                          isRecording 
                            ? 'bg-red-500/20 text-red-400 border-red-500/30 animate-pulse' 
                            : 'bg-white/5 text-gray-400 border-white/10 hover:text-white'
                        }`}
                      >
                        <Mic className="w-3 h-3" />
                        {isRecording ? "Listening..." : "Use Microphone"}
                      </button>
                    )}
                  </label>
                  <textarea 
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Example: 'What is 15% of 950?' or 'split 8500 among 3 people with 18% tax'" 
                    className="w-full h-24 px-4 py-3 bg-black/35 border border-white/5 rounded-2xl focus:outline-none focus:border-purple-500 transition-all"
                    required
                  />
                </div>
                <button type="submit" disabled={loading} className="py-3 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white font-bold rounded-xl shadow-lg flex items-center justify-center gap-2">
                  {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Sparkles className="w-4 h-4" />}
                  <span>Evaluate with SmartCalc AI</span>
                </button>
              </form>
            )}
          </div>

          {/* Displays result and formula details */}
          {currentCalculation && (
            <div className="mt-8 p-6 rounded-2xl bg-white/5 border border-white/5 animate-slideIn">
              <div className="flex justify-between items-start gap-4">
                <div>
                  <span className="text-[10px] text-gray-500 uppercase font-bold tracking-wider">Computed Equation</span>
                  <h4 className="font-mono text-lg font-bold text-gray-200 mt-1">{currentCalculation.expression}</h4>
                </div>
                <div className="text-right">
                  <span className="text-[10px] text-gray-500 uppercase font-bold tracking-wider">Output</span>
                  <h3 className="font-mono text-2xl font-black text-purple-400 mt-1">{currentCalculation.result}</h3>
                </div>
              </div>
              {currentCalculation.explanation && (
                <div className="mt-3 pt-3 border-t border-white/5 text-xs text-gray-400">
                  <HelpCircle className="w-3.5 h-3.5 inline mr-1 text-gray-500" />
                  {currentCalculation.explanation}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
