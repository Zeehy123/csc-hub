import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../api'
import { KIND } from '../util'

const COUNTS = { mcq: [5, 10, 15, 20], theory: [2, 3, 5], scenario: [1, 2] }

export default function Practice() {
  const [params] = useSearchParams()
  const nav = useNavigate()
  const [courses, setCourses] = useState([])
  const [slug, setSlug] = useState(params.get('course') || '')
  const [topics, setTopics] = useState([])
  const [topic, setTopic] = useState(params.get('topic') || '')
  const [kind, setKind] = useState(COUNTS[params.get('kind')] ? params.get('kind') : 'mcq')
  const [count, setCount] = useState(10)
  const [timed, setTimed] = useState(false)
  const [source, setSource] = useState(['official', 'mine', 'all'].includes(params.get('source')) ? params.get('source') : 'official')
  const material = params.get('material') || ''
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    api.courses().then((c) => { setCourses(c); if (!slug && c[0]) setSlug(c[0].slug) }).catch((e) => setError(e.message))
  }, [])

  useEffect(() => {
    if (!slug) return
    api.course(slug).then((c) => setTopics(c.topics)).catch((e) => setError(e.message))
  }, [slug])

  useEffect(() => { setCount(COUNTS[kind].includes(count) ? count : COUNTS[kind][Math.min(1, COUNTS[kind].length - 1)]) }, [kind])

  const start = async () => {
    setError('')
    setBusy(true)
    try {
      const a = await api.startAttempt({ course: slug, kind, count, timed, topic: topic || null, source, material: material || null })
      nav(`/practice/${a.id}`)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  const course = courses.find((c) => c.slug === slug)

  return (
    <div style={{ '--c': course?.color || 'var(--accent)' }}>
      <section className="page-head">
        <p className="eyebrow">Practice mode</p>
        <h1>Test yourself</h1>
        <p className="muted">Choose a course and a question type. You get instant feedback and model answers.</p>
      </section>

      <section className="card setup">
        <div className="row2">
          <label>Course
            <select value={slug} onChange={(e) => { setSlug(e.target.value); setTopic('') }}>
              {courses.map((c) => <option key={c.slug} value={c.slug}>{c.code}: {c.title}</option>)}
            </select>
          </label>
          <label>Topic
            <select value={topic} onChange={(e) => setTopic(e.target.value)}>
              <option value="">All topics</option>
              {topics.map((t) => <option key={t.id} value={t.id}>{t.order}. {t.title}</option>)}
            </select>
          </label>
        </div>

        <div className="kinds">
          {Object.entries(KIND).map(([k, v]) => (
            <button key={k} type="button" className={`kind ${kind === k ? 'on' : ''}`} onClick={() => setKind(k)}>
              <span>{v.icon}</span>
              <b>{v.label}</b>
              <small>{v.blurb}</small>
            </button>
          ))}
        </div>

        <label>Questions from
          <select value={source} onChange={(e) => setSource(e.target.value)}>
            <option value="official">Official question bank</option>
            <option value="mine">My AI-generated questions</option>
            <option value="all">Both</option>
          </select>
        </label>
        {material && <p className="muted small-text">Only questions generated from the material you selected.</p>}

        <div className="row2">
          <label>{kind === 'scenario' ? 'Number of scenarios' : 'Number of questions'}
            <select value={count} onChange={(e) => setCount(Number(e.target.value))}>
              {COUNTS[kind].map((n) => <option key={n}>{n}</option>)}
            </select>
          </label>
          {kind === 'mcq' && (
            <label className="check inline">
              <input type="checkbox" checked={timed} onChange={(e) => setTimed(e.target.checked)} />
              Timed (1 minute per question)
            </label>
          )}
        </div>

        {error && <p className="error">{error}</p>}
        <button className="btn primary big" onClick={start} disabled={busy || !slug}>
          {busy ? 'Preparing…' : 'Start practice →'}
        </button>
      </section>
    </div>
  )
}
