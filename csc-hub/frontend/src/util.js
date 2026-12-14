export function timeAgo(iso) {
  const s = Math.floor((Date.now() - new Date(iso)) / 1000)
  if (s < 60) return 'just now'
  const m = Math.floor(s / 60)
  if (m < 60) return `${m}m ago`
  const h = Math.floor(m / 60)
  if (h < 24) return `${h}h ago`
  const d = Math.floor(h / 24)
  return d < 30 ? `${d}d ago` : new Date(iso).toLocaleDateString()
}

export function greeting() {
  const h = new Date().getHours()
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening'
}

export const KIND = {
  mcq: { label: 'Multiple choice', icon: '✅', blurb: 'Quick auto-graded questions with explanations.' },
  theory: { label: 'Theory', icon: '✍️', blurb: 'Write exam-style answers, then compare with the model answer.' },
  scenario: { label: 'Scenario', icon: '🧩', blurb: 'A real-world case with several linked questions.' },
}

export const RESOURCE = {
  slides: { icon: '🖥️', label: 'Slides' },
  pdf: { icon: '📄', label: 'PDF' },
  video: { icon: '🎬', label: 'Video' },
  link: { icon: '🔗', label: 'Link' },
  past: { icon: '🗂️', label: 'Past question' },
}

export function fmtTime(sec) {
  const s = Math.max(0, sec)
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`
}

export function verdict(p) {
  if (p >= 80) return 'Excellent. You are exam-ready on this one. 🔥'
  if (p >= 60) return 'Good work. A little more revision will lock it in.'
  if (p >= 40) return 'Getting there. Review the explanations below and try again.'
  return 'Keep going. Read the topic again, then retry. Every attempt helps.'
}
