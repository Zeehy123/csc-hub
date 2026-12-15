// Tiny, safe markdown renderer (headings, lists, bold, italic, code). No HTML is ever injected.
function inline(text) {
  const out = []
  const re = /(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)/g
  let last = 0
  let m
  let i = 0
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(text.slice(last, m.index))
    const t = m[0]
    if (t.startsWith('**')) out.push(<strong key={i++}>{t.slice(2, -2)}</strong>)
    else if (t.startsWith('`')) out.push(<code key={i++}>{t.slice(1, -1)}</code>)
    else out.push(<em key={i++}>{t.slice(1, -1)}</em>)
    last = m.index + t.length
  }
  if (last < text.length) out.push(text.slice(last))
  return out
}

export default function Markdown({ text }) {
  const blocks = []
  let para = []
  let list = null
  const flushPara = () => { if (para.length) { blocks.push({ t: 'p', text: para.join(' ') }); para = [] } }
  const flushList = () => { if (list) { blocks.push(list); list = null } }

  for (const raw of (text || '').split('\n')) {
    const line = raw.trimEnd()
    let m
    if (!line.trim()) { flushPara(); flushList(); continue }
    if ((m = line.match(/^(#{1,6})\s+(.*)/))) {
      flushPara(); flushList()
      blocks.push({ t: 'h', big: m[1].length <= 2, text: m[2] })
    } else if ((m = line.match(/^\s*[-*•]\s+(.*)/))) {
      flushPara()
      if (!list || list.t !== 'ul') { flushList(); list = { t: 'ul', items: [] } }
      list.items.push(m[1])
    } else if ((m = line.match(/^\s*\d+[.)]\s+(.*)/))) {
      flushPara()
      if (!list || list.t !== 'ol') { flushList(); list = { t: 'ol', items: [] } }
      list.items.push(m[1])
    } else {
      flushList()
      para.push(line.trim())
    }
  }
  flushPara(); flushList()

  return (
    <div className="markdown">
      {blocks.map((b, i) => {
        if (b.t === 'h') return b.big ? <h3 key={i}>{inline(b.text)}</h3> : <h4 key={i}>{inline(b.text)}</h4>
        if (b.t === 'ul') return <ul key={i}>{b.items.map((x, j) => <li key={j}>{inline(x)}</li>)}</ul>
        if (b.t === 'ol') return <ol key={i}>{b.items.map((x, j) => <li key={j}>{inline(x)}</li>)}</ol>
        return <p key={i}>{inline(b.text)}</p>
      })}
    </div>
  )
}
