import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth'
import Layout from './components/Layout'
import AuthPage from './pages/AuthPage'
import Dashboard from './pages/Dashboard'
import CoursePage from './pages/CoursePage'
import TopicPage from './pages/TopicPage'
import Practice from './pages/Practice'
import Quiz from './pages/Quiz'
import Results from './pages/Results'
import ProgressPage from './pages/ProgressPage'
import Materials from './pages/Materials'
import MaterialPage from './pages/MaterialPage'

function Protected() {
  const { user, loading } = useAuth()
  if (loading) return <div className="splash">🎓</div>
  return user ? <Layout /> : <Navigate to="/login" replace />
}

export default function App() {
  const { user } = useAuth()
  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/" replace /> : <AuthPage mode="login" />} />
      <Route path="/register" element={user ? <Navigate to="/" replace /> : <AuthPage mode="register" />} />
      <Route element={<Protected />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/course/:slug" element={<CoursePage />} />
        <Route path="/topic/:id" element={<TopicPage />} />
        <Route path="/materials" element={<Materials />} />
        <Route path="/materials/:id" element={<MaterialPage />} />
        <Route path="/practice" element={<Practice />} />
        <Route path="/practice/:id" element={<Quiz />} />
        <Route path="/results/:id" element={<Results />} />
        <Route path="/progress" element={<ProgressPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
