import React, { createContext, useContext, useState } from 'react'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('signalwatch_user')
    return saved ? JSON.parse(saved) : null
  })

  const login = (email, password) => {
    if (password.length >= 4) {
      const userData = { email, name: email.split('@')[0], role: 'admin' }
      setUser(userData)
      localStorage.setItem('signalwatch_user', JSON.stringify(userData))
      return true
    }
    return false
  }

  const logout = () => { setUser(null); localStorage.removeItem('signalwatch_user') }

  return (
    <AuthContext.Provider value={{ user, isAuthenticated: !!user, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
