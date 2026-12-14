import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import Ring from '../components/Ring'
import { KIND, timeAgo } from '../util'

export default function ProgressPage() {
  const [p, setP] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => { api.progress().then(setP).catch((e) => setError(e.message)) }, [])

  if (error) return <p className="error">{error}</p>
  if (!p) return <p className="muted">Loading…</p>

  return (
    <>
      <section className="page-head">
        <p className="eyebrow">Progress</p>
        <h1>How you’re doing</h1>
      </section>

      <section className="stats">
        <div className="stat"><b>{p.totals.topics_done}</b><span>topics completed</span></div>
        <div className="stat"><b>{p.totals.attempts}</b><span>practice sessions</span></div>
        <div className="stat"><b>{p.totals.avg_percent != null ? `${p.totals.avg_percent}%` : '–'}</b><span>average score</span></div>
      </section>

      <h2 className="section-title">By course</h2>
      <section className="prog-list">
        {p.courses.map((c) => {
          const pct = c.topic_count ? Math.round((100 * c.done_count) / c.topic_count) : 0
          return (
            <Link key={c.slug} to={`/course/${c.slug}`} className="prog-row" style={{ '--c': c.color }}>
              <div>
                <span className="code">{c.code}</span>
                <b>{c.title}</b>
                <small>{c.done_count}/{c.topic_count} topics · {c.attempts} sessions</small>
              </div>
              <div className="prog-rings">
                <Ring value={pct} size={52} stroke={5} color={c.color} />
                <Ring value={c.avg_percent ?? 0} size={52} stroke={5} color="var(--good)" label={c.avg_percent != null ? `${c.avg_percent}%` : '–'} />
              </div>
            </Link>
          )
        })}
        <p className="muted small-text">Left ring: topics completed. Right ring: average practice score.</p>
      </section>

      <h2 className="section-title">Topics to revise</h2>
      {p.weak_topics.length === 0
        ? <div className="empty"><p>Nothing flagged yet. Topics where you score under 60% will appear here.</p></div>
        : (
          <ul className="q-feed">
            {p.weak_topics.map((w) => (
              <li key={w.topic_id}>
                <Link to={`/practice?course=${w.course_slug}&topic=${w.topic_id}`}>
                  <div><b>{w.topic_title}</b><small>{w.course_code}</small></div>
                  <span className="pill warn">{w.percent}% · practise →</span>
                </Link>
              </li>
            ))}
          </ul>
        )}

      <h2 className="section-title">Recent sessions</h2>
      {p.recent.length === 0
        ? <div className="empty"><p>No sessions yet. <Link to="/practice">Start your first one.</Link></p></div>
        : (
          <ul className="q-feed">
            {p.recent.map((a) => (
              <li key={a.id}>
                <Link to={`/results/${a.id}`}>
                  <div><b>{a.course_code} · {KIND[a.kind].label}</b><small>{timeAgo(a.finished_at)}</small></div>
                  <span className={`pill ${a.percent >= 60 ? 'good' : 'warn'}`}>{a.score}/{a.total} · {a.percent}%</span>
                </Link>
              </li>
            ))}
          </ul>
        )}
    </>
  )
}
