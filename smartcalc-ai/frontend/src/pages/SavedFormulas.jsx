import React, { useState, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchFormulas, saveFormula, deleteFormula, executeCalculation } from '../store/calcSlice'
import { Plus, Trash2, Play, ChevronDown, ChevronUp, Info, HelpCircle } from 'lucide-react'

export default function SavedFormulas() {
  const dispatch = useDispatch()
  const { formulas, loading, error } = useSelector((state) => state.calc)

  // Creation form states
  const [name, setName] = useState('')
  const [expression, setExpression] = useState('')
  const [description, setDescription] = useState('')
  const [formError, setFormError] = useState('')

  // Evaluation states
  const [activeFormulaId, setActiveFormulaId] = useState(null)
  const [evalValues, setEvalValues] = useState({}) // { varName: value }
  const [evalResult, setEvalResult] = useState(null)
  const [evalLoading, setEvalLoading] = useState(false)
  const [evalError, setEvalError] = useState(null)

  useEffect(() => {
    dispatch(fetchFormulas())
  }, [dispatch])

  // Helper to extract variables from expression
  const getVariables = (expr) => {
    if (!expr) return []
    const mathKeywords = new Set([
      'sin', 'cos', 'tan', 'sqrt', 'log', 'log10', 'exp', 'pow', 'abs', 'pi', 'e'
    ])
    // Find all alphabetical blocks
    const matches = expr.match(/[a-zA-Z]+/g) || []
    const vars = new Set()
    
    matches.forEach((m) => {
      const lower = m.toLowerCase()
      if (!mathKeywords.has(lower)) {
        vars.add(m)
      }
    })
    
    return Array.from(vars)
  }

  // Handle new formula submission
  const handleSubmit = (e) => {
    e.preventDefault()
    setFormError('')

    if (!name.trim() || !expression.trim()) {
      setFormError('Formula Name and Expression are required.')
      return
    }

    dispatch(
      saveFormula({
        name: name.trim(),
        formula_expression: expression.trim(),
        description: description.trim(),
      })
    ).then((res) => {
      if (!res.error) {
        // Clear form
        setName('')
        setExpression('')
        setDescription('')
      } else {
        setFormError(res.payload?.error || 'Failed to save formula.')
      }
    })
  }

  // Handle formula deletion
  const handleDelete = (id, formulaName) => {
    if (window.confirm(`Are you sure you want to delete "${formulaName}"?`)) {
      dispatch(deleteFormula(id))
      if (activeFormulaId === id) {
        setActiveFormulaId(null)
        setEvalResult(null)
      }
    }
  }

  // Toggle evaluation panel
  const handleToggleEval = (formula) => {
    if (activeFormulaId === formula.id) {
      setActiveFormulaId(null)
      setEvalResult(null)
      setEvalError(null)
    } else {
      setActiveFormulaId(formula.id)
      setEvalResult(null)
      setEvalError(null)
      // Initialize inputs for variables
      const vars = getVariables(formula.formula_expression)
      const initialValues = {}
      vars.forEach((v) => {
        initialValues[v] = ''
      })
      setEvalValues(initialValues)
    }
  }

  // Handle variable input change
  const handleValChange = (varName, value) => {
    setEvalValues((prev) => ({
      ...prev,
      [varName]: value,
    }))
  }

  // Execute formula evaluation
  const handleEvaluate = (e, formula) => {
    e.preventDefault()
    setEvalError(null)
    setEvalResult(null)
    setEvalLoading(true)

    // Substitute variables in expression
    let finalExpr = formula.formula_expression
    const vars = getVariables(formula.formula_expression)

    // Verify all variables are filled
    for (const v of vars) {
      if (evalValues[v] === undefined || evalValues[v] === '') {
        setEvalError(`Please specify a value for variable "${v}".`)
        setEvalLoading(false)
        return
      }
      // Replace variable (using word boundary check to avoid partial matching)
      const regex = new RegExp(`\\b${v}\\b`, 'g')
      finalExpr = finalExpr.replace(regex, `(${evalValues[v]})`)
    }

    // Submit calculation backend (using scientific mode for expression parsing)
    dispatch(
      executeCalculation({
        mode: 'scientific',
        expression: finalExpr,
        sentiment: 'neutral',
      })
    ).then((res) => {
      setEvalLoading(false)
      if (!res.error && res.payload?.result) {
        setEvalResult(res.payload.result)
      } else {
        setEvalError(res.payload || 'Evaluation failed. Check your expression or parameters.')
      }
    })
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
      {/* Left Pane: Creation Console */}
      <div className="glass-panel p-6 rounded-3xl bg-slate-900/25 border-white/5 flex flex-col gap-5 h-fit">
        <div>
          <h2 className="text-base font-bold text-gray-100 uppercase tracking-wide">
            Register Formula
          </h2>
          <p className="text-xs text-gray-500 font-semibold mt-1">
            Build reusable equations with custom variables for automated parsing.
          </p>
        </div>

        {formError && (
          <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs font-semibold">
            {formError}
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <label className="text-xs text-gray-500 font-semibold uppercase">Formula Title</label>
            <input
              type="text"
              placeholder="e.g. Pythagorean Theorem"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none focus:border-blue-500 text-sm text-gray-200"
              required
            />
          </div>

          <div className="flex flex-col gap-1.5">
            <label className="text-xs text-gray-500 font-semibold uppercase flex justify-between">
              <span>Equation Expression</span>
              <span className="text-[10px] text-gray-500 normal-case">Variables: x, y, a, b</span>
            </label>
            <input
              type="text"
              placeholder="e.g. sqrt(a^2 + b^2)"
              value={expression}
              onChange={(e) => setExpression(e.target.value)}
              className="w-full px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none focus:border-blue-500 text-sm font-mono text-gray-200"
              required
            />
          </div>

          <div className="flex flex-col gap-1.5">
            <label className="text-xs text-gray-500 font-semibold uppercase">Short Description</label>
            <textarea
              placeholder="Describe the mathematical operation..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full h-20 px-4 py-2.5 bg-black/35 border border-white/5 rounded-xl focus:outline-none focus:border-blue-500 text-sm text-gray-200"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="py-3 bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-xl shadow-lg mt-2 flex items-center justify-center gap-2 transition-all"
          >
            <Plus className="w-4 h-4" />
            <span>Store Equation</span>
          </button>
        </form>
      </div>

      {/* Right Pane: Formula Repository List */}
      <div className="lg:col-span-2 flex flex-col gap-6">
        <div className="glass-panel p-6 rounded-3xl bg-slate-900/35 border-white/5 flex flex-col gap-6 min-h-[480px]">
          <div>
            <h2 className="text-base font-bold text-gray-100 uppercase tracking-wide">
              Formula Repository
            </h2>
            <p className="text-xs text-gray-500 font-semibold mt-1">
              Select any saved formula, inspect mathematical variables, and compute instant outputs.
            </p>
          </div>

          {/* List of Formulas */}
          <div className="flex flex-col gap-4">
            {formulas.length > 0 ? (
              formulas.map((formula) => {
                const vars = getVariables(formula.formula_expression)
                const isExpanded = activeFormulaId === formula.id

                return (
                  <div
                    key={formula.id}
                    className="rounded-2xl border border-white/5 bg-slate-900/20 hover:border-purple-500/20 transition-all duration-300 overflow-hidden"
                  >
                    {/* Header Summary */}
                    <div className="p-5 flex items-center justify-between gap-4 flex-wrap">
                      <div className="flex-grow min-w-0">
                        <div className="flex items-center gap-2">
                          <h3 className="font-bold text-white text-sm truncate">{formula.name}</h3>
                          <span className="px-2 py-0.5 rounded-full text-[9px] font-bold bg-purple-500/10 text-purple-400 border border-purple-500/20 uppercase">
                            {vars.length > 0 ? `${vars.length} vars` : 'Static'}
                          </span>
                        </div>
                        <p className="text-xs text-gray-400 mt-1 font-mono bg-black/25 px-3 py-1.5 rounded-lg w-fit">
                          {formula.formula_expression}
                        </p>
                        {formula.description && (
                          <p className="text-xs text-gray-500 mt-2 flex items-start gap-1">
                            <Info className="w-3.5 h-3.5 mt-0.5 text-gray-600 shrink-0" />
                            <span>{formula.description}</span>
                          </p>
                        )}
                      </div>

                      <div className="flex items-center gap-2 shrink-0">
                        <button
                          onClick={() => handleToggleEval(formula)}
                          className={`flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold transition-all ${
                            isExpanded
                              ? 'bg-purple-600 text-white shadow-lg'
                              : 'bg-white/5 border border-white/5 text-gray-300 hover:text-white hover:bg-white/10'
                          }`}
                        >
                          <Play className="w-3.5 h-3.5" />
                          <span>Run</span>
                          {isExpanded ? (
                            <ChevronUp className="w-3 h-3 ml-1" />
                          ) : (
                            <ChevronDown className="w-3 h-3 ml-1" />
                          )}
                        </button>
                        <button
                          onClick={() => handleDelete(formula.id, formula.name)}
                          className="p-2 bg-white/5 border border-white/5 text-gray-500 hover:text-red-400 rounded-xl hover:bg-red-500/10 transition-all"
                          title="Delete Formula"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>

                    {/* Expandable Evaluation Module */}
                    {isExpanded && (
                      <div className="bg-black/20 border-t border-white/5 p-5 animate-slideDown">
                        <form onSubmit={(e) => handleEvaluate(e, formula)} className="flex flex-col gap-4">
                          <h4 className="text-xs text-gray-400 font-bold uppercase tracking-wider">
                            Assign Parameters
                          </h4>

                          {evalError && (
                            <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs font-semibold">
                              {evalError}
                            </div>
                          )}

                          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 items-end">
                            {vars.map((v) => (
                              <div key={v} className="flex flex-col gap-1">
                                <label className="text-[11px] text-gray-500 font-bold uppercase font-mono">
                                  Variable [{v}]
                                </label>
                                <input
                                  type="number"
                                  step="any"
                                  required
                                  value={evalValues[v] || ''}
                                  onChange={(e) => handleValChange(v, e.target.value)}
                                  placeholder="0.0"
                                  className="w-full px-3 py-2 bg-black/45 border border-white/5 rounded-xl text-sm text-gray-200 focus:outline-none focus:border-purple-500 font-mono"
                                />
                              </div>
                            ))}

                            <button
                              type="submit"
                              disabled={evalLoading}
                              className="py-2 px-4 bg-purple-600 hover:bg-purple-500 text-white font-bold rounded-xl text-xs transition-all shadow-md flex items-center justify-center gap-1.5 h-[38px]"
                            >
                              {evalLoading ? 'Processing...' : 'Compute'}
                            </button>
                          </div>

                          {/* Evaluation output display */}
                          {evalResult !== null && (
                            <div className="mt-2 p-4 rounded-xl bg-purple-500/10 border border-purple-500/20 flex items-center justify-between">
                              <div>
                                <span className="text-[10px] text-gray-500 uppercase font-bold tracking-wider font-mono">
                                  Output Result
                                </span>
                                <h3 className="text-base font-black text-white mt-0.5">
                                  {formula.name} Evaluated
                                </h3>
                              </div>
                              <div className="text-right">
                                <span className="text-2xl font-black text-purple-400 font-mono">
                                  {evalResult}
                                </span>
                              </div>
                            </div>
                          )}
                        </form>
                      </div>
                    )}
                  </div>
                )
              })
            ) : (
              <div className="flex flex-col items-center justify-center gap-3 py-16 text-center">
                <HelpCircle className="w-10 h-10 text-gray-700" />
                <div>
                  <p className="text-sm font-semibold text-gray-400">No Custom Equations Found</p>
                  <p className="text-xs text-gray-600 mt-1 max-w-xs">
                    Get started by storing math formulas with standard variables on the left.
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
