import { useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import { fmtTime } from '../util'

export default function Quiz() {
  const { id } = useParams()
  const nav = useNavigate()
  const [att, setAtt] = useState(null)
  const [idx, setIdx] = useState(0)
  const [answers, setAnswers] = useState({})     // itemId -> {choice, text, self_score}
  const [revealed, setRevealed] = useState({})   // itemId -> {model_answer, marking_scheme}
  const [left, setLeft] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const submitting = useRef(false)
  const latest = useRef({})
  latest.current = answers

  useEffect(() => {
    api.attempt(id).then((a) => {
      if (a.finished) { nav(`/results/${id}`, { replace: true }); return }
      setAtt(a)
      if (a.time_limit_sec) setLeft(a.time_limit_sec)
    }).catch((e) => setError(e.message))
  }, [id])

  const submit = async () => {
    if (submitting.current) return
    submitting.current = true
    setBusy(true)
    try {
      const payload = att.items.map((it) => ({ item: it.id, ...(latest.current[it.id] || {}) }))
      await api.submit(id, payload)
      nav(`/results/${id}`, { replace: true })
    } catch (e) {
      setError(e.message)
      submitting.current = false
      setBusy(false)
    }
  }

  // countdown
  useEffect(() => {
    if (left === null) return
    if (left <= 0) { submit(); return }
    const t = setTimeout(() => setLeft((s) => s - 1), 1000)
    return () => clearTimeout(t)
  }, [left])

  if (error && !att) return <p className="error">{error}</p>
  if (!att) return <p className="muted">Preparing your questions…</p>

  const item = att.items[idx]
  const ans = answers[item.id] || {}
  const isLast = idx === att.items.length - 1
  const answered = (it) => {
    const a = answers[it.id]
    return a && (a.choice != null || (a.text && a.text.trim()))
  }
  const unansweredCount = att.items.filter((it) => !answered(it)).length

  const set = (patch) => setAnswers((a) => ({ ...a, [item.id]: { ...a[item.id], ...patch } }))

  const reveal = async () => {
    try {
      const m = await api.modelAnswer(item.id)
      setRevealed((r) => ({ ...r, [item.id]: m }))
    } catch (e) { setError(e.message) }
  }

  const finish = () => {
    if (unansweredCount > 0 && !confirm(`${unansweredCount} question(s) are unanswered. Submit anyway?`)) return
    submit()
  }

  const rev = revealed[item.id]
  const scenarioPartNo = item.scenario
    ? att.items.filter((x) => x.scenario?.id === item.scenario.id).findIndex((x) => x.id === item.id) + 1
    : null

  return (
    <div style={{ '--c': att.course.color }} className="quiz">
      <div className="quiz-top">
        <span className="code">{att.course.code}</span>
        <span className="muted">Question {idx + 1} of {att.items.length}</span>
        {left !== null && <span className={`timer ${left < 30 ? 'low' : ''}`}>⏱ {fmtTime(left)}</span>}
      </div>
      <div className="bar"><i style={{ width: `${((idx + 1) / att.items.length) * 100}%` }} /></div>

      {item.scenario && (
        <div className="case">
          <small>SCENARIO</small>
          <h3>{item.scenario.title}</h3>
          <p>{item.scenario.case_text}</p>
        </div>
      )}

      <article className="question card">
        <div className="q-meta">
          <span className="pill">{item.topic_title}</span>
          <span className="pill">{item.marks} {item.marks === 1 ? 'mark' : 'marks'}</span>
          <span className="pill">{item.difficulty}</span>
          {item.ai_generated && <span className="pill ai">✨ AI-generated</span>}
        </div>
        <h2>{scenarioPartNo ? `Part ${scenarioPartNo}: ` : ''}{item.text}</h2>

        {item.kind === 'mcq' && (
          <div className="choices">
            {item.choices.map((c, i) => (
              <button key={c.id} className={`choice ${ans.choice === c.id ? 'on' : ''}`} onClick={() => set({ choice: c.id })}>
                <b>{String.fromCharCode(65 + i)}</b>{c.text}
              </button>
            ))}
          </div>
        )}

        {item.kind !== 'mcq' && (
          <>
            <textarea rows={9} value={ans.text || ''} onChange={(e) => set({ text: e.target.value })}
                      placeholder="Write your answer as you would in the exam hall…" />
            {!rev && <button className="btn" onClick={reveal}>Reveal model answer &amp; marking scheme</button>}
            {rev && (
              <div className="model">
                <h4>Model answer</h4>
                <p>{rev.model_answer}</p>
                <h4>Marking scheme</h4>
                <p>{rev.marking_scheme}</p>
                <h4>Score yourself honestly (out of {item.marks})</h4>
                <div className="scores">
                  {Array.from({ length: item.marks + 1 }, (_, n) => (
                    <button key={n} className={`score ${ans.self_score === n ? 'on' : ''}`} onClick={() => set({ self_score: n })}>{n}</button>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </article>

      {error && <p className="error">{error}</p>}

      <div className="dots">
        {att.items.map((it, i) => (
          <button key={it.id} className={`dot ${i === idx ? 'cur' : ''} ${answered(it) ? 'ok' : ''}`}
                  onClick={() => setIdx(i)} aria-label={`Question ${i + 1}`}>{i + 1}</button>
        ))}
      </div>

      <div className="pager">
        <button className="btn" disabled={idx === 0} onClick={() => setIdx(idx - 1)}>← Back</button>
        {isLast
          ? <button className="btn primary" disabled={busy} onClick={finish}>{busy ? 'Submitting…' : 'Finish & see results'}</button>
          : <button className="btn primary" onClick={() => setIdx(idx + 1)}>Next →</button>}
      </div>
    </div>
  )
}
