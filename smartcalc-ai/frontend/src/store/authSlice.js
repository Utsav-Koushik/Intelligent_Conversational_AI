import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Get initial state
const token = localStorage.getItem('access_token')
const userStr = localStorage.getItem('user_details')

const initialState = {
  user: userStr ? JSON.parse(userStr) : null,
  token: token || null,
  loading: false,
  error: null,
}

// 1. Login Async Thunk
export const loginUser = createAsyncThunk(
  'auth/loginUser',
  async (credentials, { rejectWithValue }) => {
    try {
      // Fetch JWT tokens
      const tokenRes = await axios.post(`${API_URL}/api/auth/token/`, credentials)
      const accessToken = tokenRes.data.access
      const refreshToken = tokenRes.data.refresh
      
      localStorage.setItem('access_token', accessToken)
      localStorage.setItem('refresh_token', refreshToken)

      // Fetch user profile settings
      const profileRes = await axios.get(`${API_URL}/api/profile/`, {
        headers: { Authorization: `Bearer ${accessToken}` }
      })

      localStorage.setItem('user_details', JSON.stringify(profileRes.data))
      return { token: accessToken, user: profileRes.data }

    } catch (err) {
      const errorMsg = err.response?.data?.detail || err.response?.data?.non_field_errors?.[0] || 'Authentication Failed'
      return rejectWithValue(errorMsg)
    }
  }
)

// 2. Register Async Thunk
export const registerUser = createAsyncThunk(
  'auth/registerUser',
  async (details, { rejectWithValue }) => {
    try {
      await axios.post(`${API_URL}/api/auth/register/`, details)
      return true
    } catch (err) {
      const errorMsg = err.response?.data?.username?.[0] || err.response?.data?.email?.[0] || 'Registration failed.'
      return rejectWithValue(errorMsg)
    }
  }
)

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    logoutUser(state) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user_details')
      state.user = null
      state.token = null
      state.error = null
    },
    clearAuthError(state) {
      state.error = null
    }
  },
  extraReducers: (builder) => {
    builder
      // Login actions
      .addCase(loginUser.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(loginUser.fulfilled, (state, action) => {
        state.loading = false
        state.token = action.payload.token
        state.user = action.payload.user
      })
      .addCase(loginUser.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
  }
})

export const { logoutUser, clearAuthError } = authSlice.actions
export default authSlice.reducer
