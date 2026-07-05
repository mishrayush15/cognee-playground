export type ViewKey =
  | 'dashboard'
  | 'repositories'
  | 'graph'
  | 'timeline'
  | 'chat'
  | 'documents'
  | 'memory'
  | 'settings'

export type JobStatus = 'queued' | 'running' | 'completed' | 'failed'

export type Job = {
  id: string
  kind: string
  title: string
  dataset: string
  status: JobStatus
  progress: number
  detail: string
  created_at: string
  updated_at: string
  result?: Record<string, unknown> | null
  error?: string | null
}

export type Activity = {
  id: string
  type: string
  title: string
  detail: string
  dataset: string
  status: 'success' | 'running' | 'failed'
  created_at: string
  metadata: Record<string, unknown>
}

export type GraphPreview = {
  nodes: Array<{
    id: string
    type?: string
    data: { label: string; kind?: string }
    position: { x: number; y: number }
  }>
  edges: Array<{
    id: string
    source: string
    target: string
    label?: string
  }>
}

export type ActivityResponse = {
  activities: Activity[]
  jobs: Job[]
}

export type RecallResponse = {
  answer: string
  raw_results: Array<Record<string, unknown>>
  dataset: string
}
