import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import Markdown from '../components/Markdown'

const LEVELS = [
  ['simple', '🌱 Simple'],
  ['detailed', '📘 Detailed'],
  ['exam', '🎯 Exam-focused'],
]

export default function MaterialPage() {
  const { id } = useParams()
  const nav = useNavigate()
  const [m, setM] = useState(null)
  const [status, setStatus] = useState(null)
  const [tab, setTab] = useState('explain')
  const [level, setLevel] = useState('simple')
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')

  const [chat, setChat] = useState([])
  const [q, setQ] = useState('')

  const [questions, setQuestions] = useState(null)
  const [gen, setGen] = useState({ mcq: 5, theory: 2, scenario: 1, difficulty: 'mixed', focus: '' })
  const [notice, setNotice] = useState('')
  const [open, setOpen] = useState({})

  useEffect(() => {
    api.material(id).then(setM).catch((e) => setError(e.message))
    api.aiStatus().then(setStatus).catch(() => {})
  }, [id])

  useEffect(() => {
    if (tab === 'questions' && questions === null) api.materialQuestions(id).then(setQuestions).catch((e) => setError(e.message))
  }, [tab, id])

  if (error && !m) return <p className="error">{error}</p>
  if (!m) return <p className="muted">Loading…</p>

  const run = async (label, fn) => {
    setError('')
    setNotice('')
    setBusy(label)
    try { await fn() } catch (e) { setError(e.message) } finally { setBusy('') }
  }

  const getInsight = (kind, lvl = '', refresh = false) => run(`${kind}:${lvl}`, async () => {
    const r = await api.insight(id, { kind, level: lvl, refresh })
    setM((cur) => ({ ...cur, insights: { ...cur.insights, [r.key]: r.content } }))
  })

  const explainKey = `explain:${level}`
  const explained = m.insights[explainKey]
  const summary = m.insights.summary
  const terms = m.insights.key_terms

  const ask = (e) => {
    e.preventDefault()
    const question = q.trim()
    if (!question) return
    run('ask', async () => {
      const r = await api.askMaterial(id, question)
      setChat((c) => [{ q: question, a: r.answer }, ...c])
      setQ('')
    })
  }

  const generate = (e) => {
    e.preventDefault()
    run('gen', async () => {
      const r = await api.generate(id, gen)
      const c = r.created
      setNotice(`Added ${c.mcq} multiple choice, ${c.theory} theory and ${c.scenario} scenario question(s)${r.skipped ? `. Skipped ${r.skipped} duplicate(s)` : ''}.`)
      setQuestions(await api.materialQuestions(id))
      setM((cur) => ({ ...cur, question_count: (cur.question_count || 0) + c.mcq + c.theory + c.scenario * 2 }))
    })
  }

  const removeQ = async (qid) => {
    if (!confirm('Delete this question?')) return
    try {
      await api.deleteGenerated(qid)
      setQuestions((l) => l.filter((x) => x.id !== qid))
    } catch (e) { setError(e.message) }
  }

  const removeMaterial = async () => {
    if (!confirm('Delete this material and all questions generated from it?')) return
    try { await api.deleteMaterial(id); nav('/materials') } catch (e) { setError(e.message) }
  }

  const grouped = []
  const seen = new Set()
  for (const it of questions || []) {
    if (it.scenario) {
      if (seen.has(it.scenario.id)) continue
      seen.add(it.scenario.id)
      grouped.push({ kind: 'scenario', key: `s${it.scenario.id}`, scenario: it.scenario,
                     parts: questions.filter((x) => x.scenario?.id === it.scenario.id).sort((a, b) => a.id - b.id) })
    } else {
      grouped.push({ kind: it.kind, key: `i${it.id}`, item: it })
    }
  }
  const toggle = (k) => setOpen((o) => ({ ...o, [k]: !o[k] }))
  const practiceBase = `/practice?course=${m.course.slug}&source=mine&material=${m.id}`

  return (
    <div style={{ '--c': m.course.color }}>
      <Link to="/materials" className="back">← My materials</Link>

      <section className="course-hero">
        <span className="code">{m.course.code}{m.topic ? ` · ${m.topic.title}` : ''}</span>
        <h1>{m.title}</h1>
        <div className="meta">
          <span>{m.kind === 'file' ? `📄 ${m.filename}` : m.kind === 'link' ? '🔗 Web link' : '📝 Pasted text'}</span>
          <span>{m.char_count.toLocaleString()} characters</span>
          <span>{m.question_count} AI questions</span>
        </div>
        {m.truncated && <p className="muted small-text">This material was very long, so only the first part was kept.</p>}
      </section>

      {status?.demo && (
        <div className="banner"><b>Demo mode.</b> The AI is simulated, so results are basic. A real AI can be connected by the app admin.</div>
      )}

      <div className="tabs">
        {[['explain', 'Explain'], ['terms', 'Key terms'], ['ask', 'Ask'], ['questions', 'Practice questions'], ['source', 'Source']].map(([k, label]) => (
          <button key={k} className={tab === k ? 'on' : ''} onClick={() => setTab(k)}>{label}</button>
        ))}
      </div>

      {error && <p className="error">{error}</p>}

      {tab === 'explain' && (
        <section className="ai-panel">
          <div className="seg">
            {LEVELS.map(([k, label]) => (
              <button key={k} className={level === k ? 'on' : ''} onClick={() => setLevel(k)}>{label}</button>
            ))}
          </div>
          {!explained && (
            <button className="btn primary" disabled={Boolean(busy)} onClick={() => getInsight('explain', level)}>
              {busy === explainKey ? 'Thinking…' : 'Explain this material'}
            </button>
          )}
          {explained && (
            <article className="card"><Markdown text={explained.text} />
              <button className="linklike" disabled={Boolean(busy)} onClick={() => getInsight('explain', level, true)}>
                {busy === explainKey ? 'Thinking…' : '↻ Explain again'}
              </button>
            </article>
          )}

          <h3 className="sub">Quick summary</h3>
          {!summary && (
            <button className="btn" disabled={Boolean(busy)} onClick={() => getInsight('summary')}>
              {busy === 'summary:' ? 'Thinking…' : 'Summarise'}
            </button>
          )}
          {summary && <article className="card"><Markdown text={summary.text} /></article>}
        </section>
      )}

      {tab === 'terms' && (
        <section className="ai-panel">
          {!terms && (
            <button className="btn primary" disabled={Boolean(busy)} onClick={() => getInsight('key_terms')}>
              {busy === 'key_terms:' ? 'Thinking…' : 'Find the key terms'}
            </button>
          )}
          {terms && (
            <>
              <div className="terms">
                {terms.terms.map((t, i) => (
                  <article key={i} className="term"><b>{t.term}</b><p>{t.definition}</p></article>
                ))}
                {terms.terms.length === 0 && <p className="muted">No key terms found.</p>}
              </div>
              <button className="linklike" disabled={Boolean(busy)} onClick={() => getInsight('key_terms', '', true)}>↻ Refresh</button>
            </>
          )}
        </section>
      )}

      {tab === 'ask' && (
        <section className="ai-panel">
          <form className="ask-row" onSubmit={ask}>
            <input value={q} onChange={(e) => setQ(e.target.value)} maxLength={500}
                   placeholder="Ask anything about this material, e.g. “What is the difference between…?”" />
            <button className="btn primary" disabled={busy === 'ask'}>{busy === 'ask' ? 'Thinking…' : 'Ask'}</button>
          </form>
          {chat.length === 0 && <div className="empty"><p>Ask a question and the answer will come from your material.</p></div>}
          {chat.map((c, i) => (
            <article key={i} className="card chat">
              <p className="you">🙋 {c.q}</p>
              <Markdown text={c.a} />
            </article>
          ))}
        </section>
      )}

      {tab === 'questions' && (
        <section className="ai-panel">
          <form className="card gen" onSubmit={generate}>
            <h3>Make practice questions</h3>
            <div className="row4">
              <label>Multiple choice
                <select value={gen.mcq} onChange={(e) => setGen({ ...gen, mcq: Number(e.target.value) })}>
                  {[0, 3, 5, 8, 10].map((n) => <option key={n}>{n}</option>)}
                </select>
              </label>
              <label>Theory
                <select value={gen.theory} onChange={(e) => setGen({ ...gen, theory: Number(e.target.value) })}>
                  {[0, 1, 2, 3, 5].map((n) => <option key={n}>{n}</option>)}
                </select>
              </label>
              <label>Scenario
                <select value={gen.scenario} onChange={(e) => setGen({ ...gen, scenario: Number(e.target.value) })}>
                  {[0, 1, 2].map((n) => <option key={n}>{n}</option>)}
                </select>
              </label>
              <label>Difficulty
                <select value={gen.difficulty} onChange={(e) => setGen({ ...gen, difficulty: e.target.value })}>
                  <option value="mixed">Mixed</option><option value="easy">Easy</option>
                  <option value="medium">Medium</option><option value="hard">Hard</option>
                </select>
              </label>
            </div>
            <label>Focus on (optional)
              <input value={gen.focus} maxLength={200} onChange={(e) => setGen({ ...gen, focus: e.target.value })}
                     placeholder="e.g. unit testing, or a heading from your notes" />
            </label>
            <button className="btn primary" disabled={busy === 'gen'}>{busy === 'gen' ? 'Writing questions…' : '✨ Generate questions'}</button>
            {notice && <p className="ok">{notice}</p>}
            <p className="muted small-text">AI-made questions can contain mistakes. Check answers against your lecturer’s notes.</p>
          </form>

          {questions?.length > 0 && (
            <div className="kind-row">
              <Link className="btn small" to={`${practiceBase}&kind=mcq`}>✅ Practise multiple choice</Link>
              <Link className="btn small" to={`${practiceBase}&kind=theory`}>✍️ Practise theory</Link>
              <Link className="btn small" to={`${practiceBase}&kind=scenario`}>🧩 Practise scenarios</Link>
            </div>
          )}

          {questions === null && <p className="muted">Loading…</p>}
          {questions?.length === 0 && <div className="empty"><p>No questions yet. Generate some above.</p></div>}

          <ul className="qlist">
            {grouped.map((g) => (
              <li key={g.key} className="qitem">
                <button className="qhead" onClick={() => toggle(g.key)}>
                  <span className="pill">{g.kind === 'mcq' ? 'MCQ' : g.kind === 'theory' ? 'Theory' : 'Scenario'}</span>
                  <b>{g.kind === 'scenario' ? g.scenario.title : g.item.text}</b>
                  <span className="go">{open[g.key] ? '▾' : '▸'}</span>
                </button>
                {open[g.key] && g.kind === 'mcq' && (
                  <div className="qbody">
                    <ul className="opts">
                      {g.item.choices.map((c, i) => (
                        <li key={i} className={c.is_correct ? 'right' : ''}>{String.fromCharCode(65 + i)}. {c.text} {c.is_correct && '✓'}</li>
                      ))}
                    </ul>
                    {g.item.explanation && <p className="explain">💡 {g.item.explanation}</p>}
                    <button className="linklike danger" onClick={() => removeQ(g.item.id)}>Delete</button>
                  </div>
                )}
                {open[g.key] && g.kind === 'theory' && (
                  <div className="qbody">
                    <p className="muted small-text">{g.item.marks} marks</p>
                    <h4>Model answer</h4><p className="pre">{g.item.model_answer}</p>
                    <h4>Marking scheme</h4><p className="pre muted">{g.item.marking_scheme}</p>
                    <button className="linklike danger" onClick={() => removeQ(g.item.id)}>Delete</button>
                  </div>
                )}
                {open[g.key] && g.kind === 'scenario' && (
                  <div className="qbody">
                    <div className="case"><small>SCENARIO</small><p>{g.scenario.case_text}</p></div>
                    {g.parts.map((p, n) => (
                      <div key={p.id} className="part">
                        <b>Part {n + 1} ({p.marks} marks): {p.text}</b>
                        <h4>Model answer</h4><p className="pre">{p.model_answer}</p>
                        <h4>Marking scheme</h4><p className="pre muted">{p.marking_scheme}</p>
                        <button className="linklike danger" onClick={() => removeQ(p.id)}>Delete part</button>
                      </div>
                    ))}
                  </div>
                )}
              </li>
            ))}
          </ul>
        </section>
      )}

      {tab === 'source' && (
        <section className="ai-panel">
          {m.source_url && <p><a href={m.source_url} target="_blank" rel="noopener noreferrer">Open the original link ↗</a></p>}
          <h3 className="sub">Preview of the text I read</h3>
          <pre className="preview">{m.preview}{m.char_count > m.preview.length ? '\n\n…' : ''}</pre>
          <button className="linklike danger" onClick={removeMaterial}>Delete this material</button>
        </section>
      )}
    </div>
  )
}
