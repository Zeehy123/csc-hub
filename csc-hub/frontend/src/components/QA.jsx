import { useEffect, useState } from 'react'
import { api } from '../api'
import { useAuth } from '../auth'
import { timeAgo } from '../util'

export default function QA({ topicId, initialQ }) {
  const { user } = useAuth()
  const [list, setList] = useState(null)
  const [open, setOpen] = useState(initialQ ? Number(initialQ) : null)
  const [detail, setDetail] = useState(null)
  const [asking, setAsking] = useState(false)
  const [form, setForm] = useState({ title: '', body: '' })
  const [reply, setReply] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const loadList = () => api.topicQuestions(topicId).then(setList).catch((e) => setError(e.message))
  const loadDetail = (id) => api.question(id).then(setDetail).catch((e) => setError(e.message))

  useEffect(() => { setList(null); setDetail(null); setOpen(initialQ ? Number(initialQ) : null); loadList() }, [topicId])
  useEffect(() => { if (open) loadDetail(open); else setDetail(null) }, [open])

  const run = async (fn) => {
    setError('')
    setBusy(true)
    try { await fn() } catch (e) { setError(e.message) } finally { setBusy(false) }
  }

  const ask = (e) => {
    e.preventDefault()
    run(async () => {
      const q = await api.ask(topicId, form)
      setForm({ title: '', body: '' })
      setAsking(false)
      await loadList()
      setOpen(q.id)
    })
  }

  const send = (e) => {
    e.preventDefault()
    run(async () => {
      await api.answer(open, reply)
      setReply('')
      await loadDetail(open)
      loadList()
    })
  }

  const vote = (id) => run(async () => { await api.vote(id); await loadDetail(open) })
  const accept = (id) => run(async () => { await api.accept(id); await loadDetail(open); loadList() })
  const delAnswer = (id) => confirm('Delete this answer?') && run(async () => { await api.deleteAnswer(id); await loadDetail(open); loadList() })
  const delQuestion = () => confirm('Delete this question and its answers?') && run(async () => {
    await api.deleteQuestion(open); setOpen(null); loadList()
  })

  // ---------- one question ----------
  if (open && detail) {
    const canDelete = detail.mine || user.role === 'admin'
    return (
      <div className="qa">
        <button className="back linklike" onClick={() => setOpen(null)}>← All questions</button>
        <article className="q-main">
          <div className="q-head">
            <h3>{detail.title}</h3>
            <span className={`pill ${detail.is_resolved ? 'good' : ''}`}>{detail.is_resolved ? 'Resolved' : 'Open'}</span>
          </div>
          {detail.body && <p className="q-body">{detail.body}</p>}
          <small className="muted">Asked by {detail.author} · {timeAgo(detail.created_at)}</small>
          {canDelete && <button className="linklike danger" onClick={delQuestion}>Delete</button>}
        </article>

        <h4>{detail.answers.length} {detail.answers.length === 1 ? 'answer' : 'answers'}</h4>
        {detail.answers.map((a) => (
          <article key={a.id} className={`answer ${a.is_accepted ? 'accepted' : ''}`}>
            <div className="votes">
              <button className={a.voted ? 'on' : ''} disabled={busy || a.mine} onClick={() => vote(a.id)}
                      title={a.mine ? 'You cannot vote for your own answer' : 'Helpful'}>▲</button>
              <b>{a.vote_count}</b>
            </div>
            <div className="a-body">
              {a.is_accepted && <span className="pill good">✓ Accepted answer</span>}
              <p>{a.body}</p>
              <small className="muted">{a.author} · {timeAgo(a.created_at)}</small>
              <div className="a-actions">
                {(detail.mine || user.role === 'admin') && (
                  <button className="linklike" onClick={() => accept(a.id)} disabled={busy}>
                    {a.is_accepted ? 'Unaccept' : 'Mark as best answer'}
                  </button>
                )}
                {(a.mine || user.role === 'admin') && (
                  <button className="linklike danger" onClick={() => delAnswer(a.id)}>Delete</button>
                )}
              </div>
            </div>
          </article>
        ))}

        <form className="reply" onSubmit={send}>
          <textarea value={reply} onChange={(e) => setReply(e.target.value)} rows={4}
                    placeholder="Write a clear answer. Explain the why, not only the what." required />
          <button className="btn primary" disabled={busy}>Post answer</button>
        </form>
        {error && <p className="error">{error}</p>}
      </div>
    )
  }

  // ---------- list ----------
  return (
    <div className="qa">
      <div className="qa-bar">
        <p className="muted">Confused about something in this topic? Ask here.</p>
        <button className="btn primary small" onClick={() => setAsking(!asking)}>{asking ? 'Cancel' : '＋ Ask a question'}</button>
      </div>

      {asking && (
        <form className="card ask" onSubmit={ask}>
          <input placeholder="Your question in one line" value={form.title} maxLength={200}
                 onChange={(e) => setForm({ ...form, title: e.target.value })} required />
          <textarea rows={4} placeholder="Add details: what you tried, what part is confusing…" value={form.body}
                    onChange={(e) => setForm({ ...form, body: e.target.value })} />
          <button className="btn primary" disabled={busy}>Post question</button>
        </form>
      )}

      {error && <p className="error">{error}</p>}
      {!list && <p className="muted">Loading…</p>}
      {list?.length === 0 && !asking && (
        <div className="empty"><p>No questions on this topic yet. Be the first to ask.</p></div>
      )}
      <ul className="q-feed">
        {list?.map((q) => (
          <li key={q.id}>
            <a href="#open" onClick={(e) => { e.preventDefault(); setOpen(q.id) }}>
              <div>
                <b>{q.title}</b>
                <small>{q.author} · {timeAgo(q.created_at)}</small>
              </div>
              <span className={`pill ${q.is_resolved ? 'good' : ''}`}>
                {q.is_resolved ? 'Resolved' : `${q.answer_count} answers`}
              </span>
            </a>
          </li>
        ))}
      </ul>
    </div>
  )
}
