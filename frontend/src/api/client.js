const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Request failed: ${res.status}`)
  }
  return res.json()
}

export function fetchTopics() {
  return request('/topics')
}

export function startInterview(topic) {
  return request('/interviews', {
    method: 'POST',
    body: JSON.stringify({ topic }),
  })
}

export function submitAnswer(interviewId, answer) {
  return request(`/interviews/${interviewId}/answer`, {
    method: 'POST',
    body: JSON.stringify({ answer }),
  })
}

export function fetchSummary(interviewId) {
  return request(`/interviews/${interviewId}/summary`)
}

export function fetchInterview(interviewId) {
  return request(`/interviews/${interviewId}`)
}

export function fetchInterviews() {
  return request('/interviews')
}

export function fetchTopicInsights(topic) {
  const q = new URLSearchParams({ topic })
  return request(`/topics/insights?${q.toString()}`)
}
