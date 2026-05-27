import { configureStore } from '@reduxjs/toolkit'
import authReducer from './authSlice'
import calcReducer from './calcSlice'

const store = configureStore({
  reducer: {
    auth: authReducer,
    calc: calcReducer
  }
})

export default store
