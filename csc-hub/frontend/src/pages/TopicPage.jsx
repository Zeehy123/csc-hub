import { useEffect, useRef, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import QA from '../components/QA'
import { RESOURCE } from '../util'

const SAVE = { saved: '✓ Saved', saving: 'Saving…', unsaved: 'Unsaved…', error: '⚠ Could not save' }

export default function TopicPage() {
  const { id } = useParams()
  const [params, setParams] = useSearchParams()
  const tab = params.get('tab') || 'learn'
  const { user } = useAuth()

  const [topic, setTopic] = useState(null)
  const [error, setError] = useState('')

  const [note, setNote] = useState('')
  const [saveState, setSaveState] = useState('saved')
  const noteRef = useRef('')
  const timer = useRef(null)
  const dirty = useRef(false)
  const idRef = useRef(id)

  const [res, setRes] = useState({ kind: 'link', title: '', url: '', description: '' })
  const [adding, setAdding] = useState(false)

  const flush = async () => {
    clearTimeout(timer.current)
    if (!dirty.current) return
    setSaveState('saving')
    try {
      await api.saveNote(idRef.current, noteRef.current)
      dirty.current = false
      setSaveState('saved')
    } catch {
      setSaveState('error')
    }
  }

  useEffect(() => {
    flush()   // save any pending note of the previous topic
    idRef.current = id
    setTopic(null)
    setError('')
    api.topic(id)
      .then((t) => { setTopic(t); setNote(t.note); noteRef.current = t.note; dirty.current = false; setSaveState('saved') })
      .catch((e) => setError(e.message))
    return () => { if (dirty.current) flush() }
  }, [id])

  const onNote = (e) => {
    setNote(e.target.value)
    noteRef.current = e.target.value
    dirty.current = true
    setSaveState('unsaved')
    clearTimeout(timer.current)
    timer.current = setTimeout(flush, 800)
  }

  const setTab = (t) => setParams(t === 'learn' ? {} : { tab: t }, { replace: true })

  const toggle = async () => {
    const r = await api.toggleComplete(id)
    setTopic((t) => ({ ...t, completed: r.completed }))
  }

  const addResource = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const r = await api.addResource(id, res)
      setTopic((t) => ({ ...t, resources: [r, ...t.resources] }))
      setRes({ kind: 'link', title: '', url: '', description: '' })
      setAdding(false)
    } catch (err) { setError(err.message) }
  }

  const removeResource = async (rid) => {
    if (!confirm('Remove this resource?')) return
    try {
      await api.deleteResource(rid)
      setTopic((t) => ({ ...t, resources: t.resources.filter((r) => r.id !== rid) }))
    } catch (err) { setError(err.message) }
  }

  if (error && !topic) return <p className="error">{error}</p>
  if (!topic) return <p className="muted">Loading…</p>

  const c = topic.course
  return (
    <div style={{ '--c': c.color }}>
      <Link to={`/course/${c.slug}`} className="back">← {c.code}: {c.title}</Link>

      <section className="topic-head">
        <span className="code">{c.code} · Topic {topic.order}</span>
        <h1>{topic.title}</h1>
        <div className="kind-row">
          <button className={`btn small ${topic.completed ? 'success' : ''}`} onClick={toggle}>
            {topic.completed ? '✓ Completed' : 'Mark as completed'}
          </button>
          <Link className="btn small" to={`/practice?course=${c.slug}&topic=${topic.id}`}>🎯 Practise this topic</Link>
          <Link className="btn small" to={`/materials?course=${c.slug}&topic=${topic.id}`}>✨ Add my own material</Link>
        </div>
      </section>

      <div className="tabs">
        <button className={tab === 'learn' ? 'on' : ''} onClick={() => setTab('learn')}>Learn</button>
        <button className={tab === 'notes' ? 'on' : ''} onClick={() => setTab('notes')}>My notes</button>
        <button className={tab === 'qa' ? 'on' : ''} onClick={() => setTab('qa')}>Questions</button>
      </div>

      {error && <p className="error">{error}</p>}

      {tab === 'learn' && (
        <section>
          {topic.summary && <p className="summary">{topic.summary}</p>}
          <div className="res-head">
            <h3>Resources</h3>
            {user.can_contribute && (
              <button className="btn small" onClick={() => setAdding(!adding)}>{adding ? 'Cancel' : '＋ Add resource'}</button>
            )}
          </div>

          {adding && (
            <form className="card ask" onSubmit={addResource}>
              <div className="row2">
                <label>Type
                  <select value={res.kind} onChange={(e) => setRes({ ...res, kind: e.target.value })}>
                    {Object.entries(RESOURCE).map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}
                  </select>
                </label>
                <label>Title
                  <input value={res.title} onChange={(e) => setRes({ ...res, title: e.target.value })} required />
                </label>
              </div>
              <label>Link (Google Drive, YouTube, website…)
                <input type="url" value={res.url} onChange={(e) => setRes({ ...res, url: e.target.value })} required placeholder="https://" />
              </label>
              <label>Short description (optional)
                <input value={res.description} onChange={(e) => setRes({ ...res, description: e.target.value })} />
              </label>
              <button className="btn primary">Add resource</button>
            </form>
          )}

          {topic.resources.length === 0 && (
            <div className="empty"><p>No resources for this topic yet.{user.can_contribute ? '' : ' Your course rep can add some.'}</p></div>
          )}
          <ul className="res-list">
            {topic.resources.map((r) => (
              <li key={r.id}>
                <a href={r.url} target="_blank" rel="noopener noreferrer">
                  <span className="ic">{RESOURCE[r.kind]?.icon}</span>
                  <div>
                    <b>{r.title}</b>
                    <small>{RESOURCE[r.kind]?.label}{r.description ? ` · ${r.description}` : ''}</small>
                  </div>
                  <span className="go">↗</span>
                </a>
                {user.can_contribute && <button className="linklike danger" onClick={() => removeResource(r.id)}>Remove</button>}
              </li>
            ))}
          </ul>
        </section>
      )}

      {tab === 'notes' && (
        <section>
          <div className="res-head">
            <h3>My notes <small className="muted">(only you can see these)</small></h3>
            <span className={`save ${saveState}`}>{SAVE[saveState]}</span>
          </div>
          <textarea className="notes" value={note} onChange={onNote} rows={16}
                    placeholder="Write key points, formulas, examples, things your lecturer stressed…" />
        </section>
      )}

      {tab === 'qa' && <QA topicId={topic.id} initialQ={params.get('q')} />}

      <div className="pager">
        {topic.prev_id ? <Link className="btn small" to={`/topic/${topic.prev_id}`}>← Previous topic</Link> : <span />}
        {topic.next_id ? <Link className="btn small" to={`/topic/${topic.next_id}`}>Next topic →</Link> : <span />}
      </div>
    </div>
  )
}
