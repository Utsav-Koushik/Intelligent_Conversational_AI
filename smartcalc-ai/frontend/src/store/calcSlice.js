import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const getHeaders = () => {
  const token = localStorage.getItem('access_token')
  return { Authorization: `Bearer ${token}` }
}

// 1. Fetch History
export const fetchHistory = createAsyncThunk(
  'calc/fetchHistory',
  async (_, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_URL}/api/history/`, { headers: getHeaders() })
      // Handle standard paginated results array if returned
      return response.data.results || response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || 'Failed to fetch history')
    }
  }
)

// 2. Clear History
export const clearHistory = createAsyncThunk(
  'calc/clearHistory',
  async (_, { rejectWithValue, dispatch }) => {
    try {
      await axios.delete(`${API_URL}/api/history/clear/`, { headers: getHeaders() })
      dispatch(fetchHistory())
      dispatch(fetchAnalytics())
      return true
    } catch (err) {
      return rejectWithValue(err.response?.data || 'Failed to clear history')
    }
  }
)

// 2.5 Delete Single History Item
export const deleteHistoryItem = createAsyncThunk(
  'calc/deleteHistoryItem',
  async (id, { rejectWithValue, dispatch }) => {
    try {
      await axios.delete(`${API_URL}/api/history/${id}/`, { headers: getHeaders() })
      dispatch(fetchHistory())
      dispatch(fetchAnalytics())
      return id
    } catch (err) {
      return rejectWithValue(err.response?.data || 'Failed to delete history item')
    }
  }
)

// 3. Fetch Analytics Dashboard metrics
export const fetchAnalytics = createAsyncThunk(
  'calc/fetchAnalytics',
  async (_, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_URL}/api/analytics/`, { headers: getHeaders() })
      return response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || 'Failed to fetch analytics')
    }
  }
)

// 4. Fetch Saved Formulas
export const fetchFormulas = createAsyncThunk(
  'calc/fetchFormulas',
  async (_, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_URL}/api/formulas/`, { headers: getHeaders() })
      return response.data.results || response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || 'Failed to fetch formulas')
    }
  }
)

// 5. Save Custom Formula
export const saveFormula = createAsyncThunk(
  'calc/saveFormula',
  async (formulaData, { rejectWithValue, dispatch }) => {
    try {
      const response = await axios.post(`${API_URL}/api/formulas/`, formulaData, { headers: getHeaders() })
      dispatch(fetchFormulas())
      return response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || 'Failed to save formula')
    }
  }
)

// 6. Delete Custom Formula
export const deleteFormula = createAsyncThunk(
  'calc/deleteFormula',
  async (formulaId, { rejectWithValue, dispatch }) => {
    try {
      await axios.delete(`${API_URL}/api/formulas/${formulaId}/`, { headers: getHeaders() })
      dispatch(fetchFormulas())
      return formulaId
    } catch (err) {
      return rejectWithValue(err.response?.data || 'Failed to delete formula')
    }
  }
)

// 7. Execute standard calculations
export const executeCalculation = createAsyncThunk(
  'calc/executeCalculation',
  async (calcData, { rejectWithValue, dispatch }) => {
    try {
      const response = await axios.post(`${API_URL}/api/calculate/`, calcData, { headers: getHeaders() })
      dispatch(fetchHistory())
      return response.data
    } catch (err) {
      const errorMsg = err.response?.data?.error || 'Calculation failed'
      return rejectWithValue(errorMsg)
    }
  }
)

// 8. Execute AI parse calculations
export const executeAICalculation = createAsyncThunk(
  'calc/executeAICalculation',
  async (queryData, { rejectWithValue, dispatch }) => {
    try {
      const response = await axios.post(`${API_URL}/api/ai-parse/`, queryData, { headers: getHeaders() })
      dispatch(fetchHistory())
      return response.data
    } catch (err) {
      const errorMsg = err.response?.data?.error || 'AI parsing failed'
      return rejectWithValue(errorMsg)
    }
  }
)

const calcSlice = createSlice({
  name: 'calc',
  initialState: {
    history: [],
    formulas: [],
    analytics: null,
    currentCalculation: null,
    loading: false,
    error: null,
  },
  reducers: {
    clearCalcError(state) {
      state.error = null
    }
  },
  extraReducers: (builder) => {
    builder
      // Fetch History
      .addCase(fetchHistory.pending, (state) => {
        state.loading = true
      })
      .addCase(fetchHistory.fulfilled, (state, action) => {
        state.loading = false
        state.history = action.payload
      })
      .addCase(fetchHistory.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      // Fetch Analytics
      .addCase(fetchAnalytics.fulfilled, (state, action) => {
        state.analytics = action.payload
      })
      // Fetch Formulas
      .addCase(fetchFormulas.fulfilled, (state, action) => {
        state.formulas = action.payload
      })
      // Execute Calculation
      .addCase(executeCalculation.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(executeCalculation.fulfilled, (state, action) => {
        state.loading = false
        state.currentCalculation = action.payload
      })
      .addCase(executeCalculation.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      // Execute AI Calculation
      .addCase(executeAICalculation.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(executeAICalculation.fulfilled, (state, action) => {
        state.loading = false
        state.currentCalculation = action.payload
      })
      .addCase(executeAICalculation.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
  }
})

export const { clearCalcError } = calcSlice.actions
export default calcSlice.reducer
