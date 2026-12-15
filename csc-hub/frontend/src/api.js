const BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api'

const store = {
  get access() { return localStorage.getItem('csc_access') },
  get refresh() { return localStorage.getItem('csc_refresh') },
  set(a, r) {
    localStorage.setItem('csc_access', a)
    if (r) localStorage.setItem('csc_refresh', r)
  },
  clear() {
    localStorage.removeItem('csc_access')
    localStorage.removeItem('csc_refresh')
  },
}

function flatten(d) {
  if (typeof d === 'string') return d
  if (d.detail) return d.detail
  return Object.entries(d).map(([k, v]) => `${k}: ${[].concat(v).join(' ')}`).join('\n')
}

async function refreshAccess() {
  if (!store.refresh) return false
  const res = await fetch(`${BASE}/auth/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh: store.refresh }),
  })
  if (!res.ok) { store.clear(); return false }
  const data = await res.json()
  store.set(data.access, data.refresh)
  return true
}

async function request(path, { method = 'GET', body, auth = true } = {}, retry = true) {
  const isForm = typeof FormData !== 'undefined' && body instanceof FormData
  const headers = isForm ? {} : { 'Content-Type': 'application/json' }
  if (auth && store.access) headers.Authorization = `Bearer ${store.access}`
  let res
  try {
    res = await fetch(`${BASE}${path}`, { method, headers, body: body ? (isForm ? body : JSON.stringify(body)) : undefined })
  } catch {
    throw new Error('Cannot reach the server. Check your connection and try again.')
  }
  if (res.status === 401 && auth && retry && (await refreshAccess())) {
    return request(path, { method, body, auth }, false)
  }
  if (!res.ok) {
    let detail = 'Something went wrong. Please try again.'
    try { detail = flatten(await res.json()) } catch { /* keep default */ }
    throw new Error(detail)
  }
  return res.status === 204 ? null : res.json()
}

export const api = {
  tokens: store,
  register: (body) => request('/auth/register/', { method: 'POST', body, auth: false }),
  async login(username, password) {
    const d = await request('/auth/login/', { method: 'POST', body: { username, password }, auth: false })
    store.set(d.access, d.refresh)
  },
  me: () => request('/auth/me/'),
  logout: () => store.clear(),

  courses: () => request('/courses/'),
  course: (slug) => request(`/courses/${slug}/`),
  courseQuestions: (slug, unanswered) => request(`/courses/${slug}/questions/${unanswered ? '?unanswered=1' : ''}`),

  topic: (id) => request(`/topics/${id}/`),
  saveNote: (id, content) => request(`/topics/${id}/note/`, { method: 'PUT', body: { content } }),
  toggleComplete: (id) => request(`/topics/${id}/complete/`, { method: 'POST' }),
  addResource: (topicId, body) => request(`/topics/${topicId}/resources/`, { method: 'POST', body }),
  deleteResource: (id) => request(`/resources/${id}/`, { method: 'DELETE' }),

  topicQuestions: (topicId) => request(`/topics/${topicId}/questions/`),
  ask: (topicId, body) => request(`/topics/${topicId}/questions/`, { method: 'POST', body }),
  question: (id) => request(`/questions/${id}/`),
  deleteQuestion: (id) => request(`/questions/${id}/`, { method: 'DELETE' }),
  answer: (qid, body) => request(`/questions/${qid}/answers/`, { method: 'POST', body: { body } }),
  deleteAnswer: (id) => request(`/answers/${id}/`, { method: 'DELETE' }),
  vote: (id) => request(`/answers/${id}/vote/`, { method: 'POST' }),
  accept: (id) => request(`/answers/${id}/accept/`, { method: 'POST' }),

  startAttempt: (body) => request('/exams/attempts/', { method: 'POST', body }),
  attempt: (id) => request(`/exams/attempts/${id}/`),
  submit: (id, answers) => request(`/exams/attempts/${id}/submit/`, { method: 'POST', body: { answers } }),
  modelAnswer: (itemId) => request(`/exams/items/${itemId}/model/`),
  progress: () => request('/exams/progress/'),

  aiStatus: () => request('/materials/ai-status/'),
  materials: (course) => request(`/materials/${course ? `?course=${course}` : ''}`),
  material: (id) => request(`/materials/${id}/`),
  addMaterial: (formData) => request('/materials/', { method: 'POST', body: formData }),
  deleteMaterial: (id) => request(`/materials/${id}/`, { method: 'DELETE' }),
  insight: (id, body) => request(`/materials/${id}/insight/`, { method: 'POST', body }),
  askMaterial: (id, question) => request(`/materials/${id}/ask/`, { method: 'POST', body: { question } }),
  generate: (id, body) => request(`/materials/${id}/generate/`, { method: 'POST', body }),
  materialQuestions: (id) => request(`/materials/${id}/questions/`),
  deleteGenerated: (id) => request(`/materials/questions/${id}/`, { method: 'DELETE' }),
}
