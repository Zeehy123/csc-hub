import { createContext, useContext, useEffect, useState } from 'react'
import { api } from './api'

const Ctx = createContext(null)
export const useAuth = () => useContext(Ctx)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!api.tokens.access) { setLoading(false); return }
    api.me().then(setUser).catch(() => api.logout()).finally(() => setLoading(false))
  }, [])

  const login = async (username, password) => {
    await api.login(username, password)
    setUser(await api.me())
  }
  const register = async (data) => {
    await api.register(data)
    await login(data.username, data.password)
  }
  const logout = () => { api.logout(); setUser(null) }

  return <Ctx.Provider value={{ user, loading, login, register, logout }}>{children}</Ctx.Provider>
}
