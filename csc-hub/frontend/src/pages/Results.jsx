import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import Ring from '../components/Ring'
import { KIND, verdict } from '../util'

export default function Results() {
  const { id } = useParams()
  const [r, setR] = useState(null)
  const [error, setError] = useState('')
  const [onlyWrong, setOnlyWrong] = useState(false)

  useEffect(() => { api.attempt(id).then(setR).catch((e) => setError(e.message)) }, [id])

  if (error) return <p className="error">{error}</p>
  if (!r) return <p className="muted">Marking…</p>
  if (!r.finished) return <p className="muted">This attempt isn’t finished yet. <Link to={`/practice/${id}`}>Continue</Link></p>

  const items = onlyWrong ? r.items.filter((i) => i.kind === 'mcq' && !i.is_correct) : r.items
  const seen = new Set()

  return (
    <div style={{ '--c': r.course.color }}>
      <section className="result-hero">
        <Ring value={r.percent} size={140} stroke={10} color={r.percent >= 60 ? 'var(--good)' : 'var(--warn)'} />
        <div>
          <p className="eyebrow">{r.course.code} · {KIND[r.kind].label}</p>
          <h1>{r.score} / {r.total} marks</h1>
          <p className="muted">{verdict(r.percent)}</p>
          <div className="kind-row">
            <Link className="btn primary small" to={`/practice?course=${r.course.slug}&kind=${r.kind}`}>Practise again</Link>
            <Link className="btn small" to={`/course/${r.course.slug}`}>Back to course</Link>
            <Link className="btn small" to="/progress">My progress</Link>
          </div>
        </div>
      </section>

      {r.kind === 'mcq' && (
        <label className="check">
          <input type="checkbox" checked={onlyWrong} onChange={(e) => setOnlyWrong(e.target.checked)} />
          Show only the ones I got wrong
        </label>
      )}

      {items.length === 0 && <div className="empty"><p>No mistakes to review. Brilliant! 🎉</p></div>}

      {items.map((it, n) => {
        const showCase = it.scenario && !seen.has(it.scenario.id)
        if (it.scenario) seen.add(it.scenario.id)
        return (
          <div key={it.id}>
            {showCase && (
              <div className="case"><small>SCENARIO</small><h3>{it.scenario.title}</h3><p>{it.scenario.case_text}</p></div>
            )}
            <article className="card review">
              <div className="q-meta">
                <span className="pill">{it.topic_title}</span>
                {it.ai_generated && <span className="pill ai">✨ AI-generated · verify with your notes</span>}
                <span className={`pill ${it.kind === 'mcq' ? (it.is_correct ? 'good' : 'bad') : ''}`}>
                  {it.awarded} / {it.marks} marks
                </span>
              </div>
              <h3>{n + 1}. {it.text}</h3>

              {it.kind === 'mcq' ? (
                <>
                  <div className="choices static">
                    {it.choices.map((c, i) => {
                      const right = c.id === it.correct_choice_id
                      const mine = c.id === it.your_choice_id
                      return (
                        <div key={c.id} className={`choice ${right ? 'right' : ''} ${mine && !right ? 'wrong' : ''}`}>
                          <b>{String.fromCharCode(65 + i)}</b>{c.text}
                          {right && <em>✓ correct</em>}
                          {mine && !right && <em>✗ your answer</em>}
                        </div>
                      )
                    })}
                    {it.your_choice_id == null && <p className="muted small-text">You skipped this question.</p>}
                  </div>
                  {it.explanation && <p className="explain">💡 {it.explanation}</p>}
                </>
              ) : (
                <>
                  <h4>Your answer</h4>
                  <p className="yours">{it.your_text || <i className="muted">No answer written.</i>}</p>
                  <h4>Model answer</h4>
                  <p>{it.model_answer}</p>
                  <h4>Marking scheme</h4>
                  <p className="muted">{it.marking_scheme}</p>
                </>
              )}
            </article>
          </div>
        )
      })}
    </div>
  )
}
