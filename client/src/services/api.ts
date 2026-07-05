import type { ActivityResponse, GraphPreview, Job, RecallResponse } from '../types'

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers:
      init?.body instanceof FormData
        ? init.headers
        : { 'Content-Type': 'application/json', ...init?.headers },
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }))
    throw new Error(String(error.detail ?? response.statusText))
  }

  return response.json() as Promise<T>
}

export const api = {
  baseUrl: API_BASE,
  health: () => request<{ status: string; jobs: number; activities: number }>('/health'),
  activity: () => request<ActivityResponse>('/api/activity'),
  graph: () => request<GraphPreview>('/api/graph/preview'),
  job: (id: string) => request<Job>(`/api/jobs/${id}`),
  rememberNote: (payload: { title: string; content: string; dataset: string }) =>
    request<{ job_id: string; status_url: string }>('/api/remember/note', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  rememberWebsite: (payload: { url: string; dataset: string }) =>
    request<{ job_id: string; status_url: string }>('/api/remember/website', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  connectRepository: (payload: { url: string; dataset?: string }) =>
    request<{ job_id: string; status_url: string }>('/api/repositories/connect', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  uploadDocument: (file: File, dataset: string) => {
    const form = new FormData()
    form.append('file', file)
    return request<{ job_id: string; status_url: string }>(
      `/api/remember/document?dataset=${encodeURIComponent(dataset)}`,
      { method: 'POST', body: form },
    )
  },
  uploadImage: (file: File, dataset: string) => {
    const form = new FormData()
    form.append('file', file)
    return request<{ job_id: string; status_url: string }>(
      `/api/remember/image?dataset=${encodeURIComponent(dataset)}`,
      { method: 'POST', body: form },
    )
  },
  recall: (payload: { question: string; dataset: string; session_id?: string }) =>
    request<RecallResponse>('/api/chat/recall', {
      method: 'POST',
      body: JSON.stringify({ session_id: 'codeatlas-ui', top_k: 8, ...payload }),
    }),
  improve: (payload: { dataset: string; build_global_context_index?: boolean }) =>
    request<{ status: string; dataset: string; result: string }>('/api/memory/improve', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  forget: (payload: { dataset: string; reason?: string; everything?: boolean; memory_only?: boolean }) =>
    request<{ status: string; dataset: string; result: unknown }>('/api/memory/forget', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
}
