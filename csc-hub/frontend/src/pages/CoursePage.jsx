import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { KIND, timeAgo } from '../util'

export default function CoursePage() {
  const { slug } = useParams()
  const [course, setCourse] = useState(null)
  const [tab, setTab] = useState('topics')
  const [feed, setFeed] = useState(null)
  const [unanswered, setUnanswered] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    setCourse(null)
    api.course(slug).then(setCourse).catch((e) => setError(e.message))
  }, [slug])

  useEffect(() => {
    if (tab !== 'community') return
    setFeed(null)
    api.courseQuestions(slug, unanswered).then(setFeed).catch((e) => setError(e.message))
  }, [tab, slug, unanswered])

  if (error) return <p className="error">{error}</p>
  if (!course) return <p className="muted">Loading…</p>

  const pct = course.topic_count ? Math.round((100 * course.done_count) / course.topic_count) : 0

  return (
    <div style={{ '--c': course.color }}>
      <Link to="/" className="back">← All courses</Link>
      <section className="course-hero">
        <span className="code">{course.code}</span>
        <h1>{course.title}</h1>
        <p className="muted">{course.description}</p>
        <div className="meta">
          <span>{course.units} units</span>
          <span>{course.status === 'C' ? 'Core' : 'Elective'}</span>
          {course.lecturers && <span>👩‍🏫 {course.lecturers}</span>}
        </div>
        <div className="bar"><i style={{ width: `${pct}%` }} /></div>
        <p className="muted small-text">{course.done_count} of {course.topic_count} topics completed ({pct}%)</p>
        <div className="kind-row">
          {Object.entries(KIND).map(([k, v]) => (
            <Link key={k} className="btn small" to={`/practice?course=${slug}&kind=${k}`}>{v.icon} {v.label}</Link>
          ))}
        </div>
      </section>

      <div className="tabs">
        <button className={tab === 'topics' ? 'on' : ''} onClick={() => setTab('topics')}>Topics</button>
        <button className={tab === 'community' ? 'on' : ''} onClick={() => setTab('community')}>Community Q&amp;A</button>
      </div>

      {tab === 'topics' && (
        <ol className="topic-list">
          {course.topics.map((t) => (
            <li key={t.id}>
              <Link to={`/topic/${t.id}`} className={t.completed ? 'done' : ''}>
                <span className="num">{t.completed ? '✓' : t.order}</span>
                <span className="t">{t.title}</span>
                <span className="go">→</span>
              </Link>
            </li>
          ))}
          {course.topics.length === 0 && <p className="muted">No topics yet.</p>}
        </ol>
      )}

      {tab === 'community' && (
        <section>
          <label className="check">
            <input type="checkbox" checked={unanswered} onChange={(e) => setUnanswered(e.target.checked)} />
            Show unresolved questions only
          </label>
          {!feed && <p className="muted">Loading questions…</p>}
          {feed?.length === 0 && (
            <div className="empty">
              <p>No questions yet. Open any topic and ask the first one. Someone else probably has the same doubt.</p>
            </div>
          )}
          <ul className="q-feed">
            {feed?.map((q) => (
              <li key={q.id}>
                <Link to={`/topic/${q.topic_id}?tab=qa&q=${q.id}`}>
                  <div>
                    <b>{q.title}</b>
                    <small>{q.topic_title} · {q.author} · {timeAgo(q.created_at)}</small>
                  </div>
                  <span className={`pill ${q.is_resolved ? 'good' : ''}`}>
                    {q.is_resolved ? 'Resolved' : `${q.answer_count} answers`}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  )
}
