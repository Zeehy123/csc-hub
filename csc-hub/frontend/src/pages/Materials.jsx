import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../api'
import { timeAgo } from '../util'

const ICON = { file: '📄', link: '🔗', text: '📝' }
const SOURCES = [
  ['file', '📄 Upload a file'],
  ['link', '🔗 Paste a link'],
  ['text', '📝 Paste text'],
]

export default function Materials() {
  const [params] = useSearchParams()
  const nav = useNavigate()
  const fileRef = useRef(null)

  const [list, setList] = useState(null)
  const [courses, setCourses] = useState([])
  const [topics, setTopics] = useState([])
  const [status, setStatus] = useState(null)
  const [adding, setAdding] = useState(Boolean(params.get('course')))

  const [kind, setKind] = useState('file')
  const [course, setCourse] = useState(params.get('course') || '')
  const [topic, setTopic] = useState(params.get('topic') || '')
  const [title, setTitle] = useState('')
  const [url, setUrl] = useState('')
  const [text, setText] = useState('')
  const [fileName, setFileName] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    api.materials().then(setList).catch((e) => setError(e.message))
    api.courses().then((c) => { setCourses(c); setCourse((cur) => cur || c[0]?.slug || '') }).catch(() => {})
    api.aiStatus().then(setStatus).catch(() => {})
  }, [])

  useEffect(() => {
    if (!course) return
    api.course(course).then((c) => setTopics(c.topics)).catch(() => setTopics([]))
  }, [course])

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    const fd = new FormData()
    fd.append('course', course)
    fd.append('kind', kind)
    if (topic) fd.append('topic', topic)
    if (title.trim()) fd.append('title', title.trim())
    if (kind === 'file') {
      const f = fileRef.current?.files?.[0]
      if (!f) { setError('Choose a file first.'); return }
      fd.append('file', f)
    }
    if (kind === 'link') fd.append('url', url.trim())
    if (kind === 'text') fd.append('text', text)
    setBusy(true)
    try {
      const m = await api.addMaterial(fd)
      nav(`/materials/${m.id}`)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const remove = async (e, m) => {
    e.preventDefault()
    e.stopPropagation()
    if (!confirm(`Delete "${m.title}"? Questions generated from it will be deleted too.`)) return
    try {
      await api.deleteMaterial(m.id)
      setList((l) => l.filter((x) => x.id !== m.id))
    } catch (err) { setError(err.message) }
  }

  return (
    <>
      <section className="page-head">
        <p className="eyebrow">AI study assistant</p>
        <h1>My materials</h1>
        <p className="muted">Add your notes, slides or a link. Get clearer explanations, key terms, and practice questions made from <em>your</em> material.</p>
      </section>

      {status?.demo && (
        <div className="banner">
          <b>Demo mode.</b> The AI here is simulated: it rearranges sentences from your material. Ask the app admin to connect a real AI for proper explanations and better questions.
        </div>
      )}

      <button className="btn primary" onClick={() => setAdding(!adding)}>{adding ? 'Close' : '＋ Add material'}</button>

      {adding && (
        <form className="card setup add-form" onSubmit={submit}>
          <div className="seg">
            {SOURCES.map(([k, label]) => (
              <button type="button" key={k} className={kind === k ? 'on' : ''} onClick={() => { setKind(k); setError('') }}>{label}</button>
            ))}
          </div>

          <div className="row2">
            <label>Course
              <select value={course} onChange={(e) => { setCourse(e.target.value); setTopic('') }} required>
                {courses.map((c) => <option key={c.slug} value={c.slug}>{c.code}: {c.title}</option>)}
              </select>
            </label>
            <label>Topic (optional)
              <select value={topic} onChange={(e) => setTopic(e.target.value)}>
                <option value="">Whole course / not sure</option>
                {topics.map((t) => <option key={t.id} value={t.id}>{t.order}. {t.title}</option>)}
              </select>
            </label>
          </div>

          {kind === 'file' && (
            <label className="drop">
              <span>{fileName || 'Choose a PDF, Word, PowerPoint, .txt or .md file (up to 10 MB)'}</span>
              <input ref={fileRef} type="file" accept=".pdf,.docx,.pptx,.txt,.md"
                     onChange={(e) => setFileName(e.target.files?.[0]?.name || '')} />
            </label>
          )}
          {kind === 'link' && (
            <label>Web address
              <input type="url" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://" required />
            </label>
          )}
          {kind === 'text' && (
            <label>Paste your notes, a transcript, or any text
              <textarea rows={9} value={text} onChange={(e) => setText(e.target.value)} required
                        placeholder="Paste text here…" />
            </label>
          )}

          <label>Title {kind !== 'text' && '(optional)'}
            <input value={title} onChange={(e) => setTitle(e.target.value)} required={kind === 'text'}
                   placeholder={kind === 'text' ? 'e.g. Lecture 3 notes' : 'Leave empty to use the file or page name'} />
          </label>

          <p className="muted small-text">
            Only the text is kept, and only you can see it. Scanned PDFs (photos of pages) can’t be read: paste the text instead.
            YouTube and Google Drive links can’t be read either: paste the transcript, or download and upload the file.
          </p>

          {error && <p className="error">{error}</p>}
          <button className="btn primary big" disabled={busy || !course}>
            {busy ? 'Reading your material…' : 'Add material'}
          </button>
        </form>
      )}

      {!adding && error && <p className="error">{error}</p>}
      {!list && !error && <p className="muted">Loading…</p>}

      {list?.length === 0 && !adding && (
        <div className="empty"><p>Nothing here yet. Add a lecture note, a PDF handout or a link to get started.</p></div>
      )}

      <section className="mat-grid">
        {list?.map((m) => (
          <Link key={m.id} to={`/materials/${m.id}`} className="mat-card" style={{ '--c': m.course.color }}>
            <div className="mat-top">
              <span className="ic">{ICON[m.kind]}</span>
              <button className="linklike danger" onClick={(e) => remove(e, m)}>Delete</button>
            </div>
            <b>{m.title}</b>
            <span className="code">{m.course.code}{m.topic ? ` · ${m.topic.title}` : ''}</span>
            <small className="muted">
              {m.char_count.toLocaleString()} characters · {m.question_count} AI questions · {timeAgo(m.created_at)}
            </small>
          </Link>
        ))}
      </section>
    </>
  )
}
