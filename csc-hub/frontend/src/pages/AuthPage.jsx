import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../auth'

const TIPS = [
  'Past questions + active recall beat re-reading. Every time.',
  'Stuck on a topic? Ask. Someone in your set has the answer.',
  'Write your own notes. You remember what you put in your own words.',
  'Ten focused questions a day will beat a panic week before exams.',
]
const LEVELS = ['100L', '200L', '300L', '400L', '500L']

export default function AuthPage({ mode }) {
  const isLogin = mode === 'login'
  const { login, register } = useAuth()
  const [form, setForm] = useState({ username: '', email: '', password: '', level: '400L', matric_no: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [slow, setSlow] = useState(false)
  const [tip, setTip] = useState(0)

  useEffect(() => {
    const t = setInterval(() => setTip((i) => (i + 1) % TIPS.length), 5000)
    return () => clearInterval(t)
  }, [])

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    const t = setTimeout(() => setSlow(true), 4000)
    try {
      if (isLogin) await login(form.username, form.password)
      else await register(form)
    } catch (err) {
      setError(err.message)
    } finally {
      clearTimeout(t)
      setSlow(false)
      setBusy(false)
    }
  }

  return (
    <main className="auth">
      <section className="hero">
        <div className="logo big"><span>&gt;_</span> CSC Hub</div>
        <h1>Study smarter.<br /><em>Pass with confidence.</em></h1>
        <p key={tip} className="tip">“{TIPS[tip]}”</p>
        <ul className="perks">
          <li><b>📚</b> Resources for every course, topic by topic</li>
          <li><b>📝</b> Your own notes, saved automatically</li>
          <li><b>💬</b> Ask questions and get answers from classmates</li>
          <li><b>🎯</b> MCQ, theory and scenario practice with model answers</li>
        </ul>
        <div className="code-chip">$ practice --course csc-437 --kind scenario<span className="cursor">▍</span></div>
      </section>

      <section className="panel">
        <form className="card form" onSubmit={submit}>
          <h2>{isLogin ? 'Welcome back' : 'Create your account'}</h2>
          <p className="muted">{isLogin ? 'Pick up where you left off.' : 'Free for every student in the class.'}</p>

          <label>Username
            <input value={form.username} onChange={set('username')} required autoComplete="username" />
          </label>
          {!isLogin && (
            <>
              <label>Email
                <input type="email" value={form.email} onChange={set('email')} required autoComplete="email" />
              </label>
              <div className="row2">
                <label>Level
                  <select value={form.level} onChange={set('level')}>
                    {LEVELS.map((l) => <option key={l}>{l}</option>)}
                  </select>
                </label>
                <label>Matric no. (optional)
                  <input value={form.matric_no} onChange={set('matric_no')} />
                </label>
              </div>
            </>
          )}
          <label>Password
            <input type="password" value={form.password} onChange={set('password')} required
                   autoComplete={isLogin ? 'current-password' : 'new-password'} />
          </label>

          {error && <p className="error">{error}</p>}
          {slow && <p className="muted">☕ Waking the server up. Free hosting can take up to a minute…</p>}

          <button className="btn primary" disabled={busy}>
            {busy ? 'One moment…' : isLogin ? 'Sign in' : 'Create account'}
          </button>
          <p className="switch">
            {isLogin ? <>New here? <Link to="/register">Create an account</Link></>
                     : <>Already registered? <Link to="/login">Sign in</Link></>}
          </p>
        </form>
      </section>
    </main>
  )
}
