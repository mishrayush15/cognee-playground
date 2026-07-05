import { useCallback, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { AppShell } from './components/AppShell'
import { api } from './services/api'
import type { Activity, GraphPreview, Job, ViewKey } from './types'
import { ChatPanel } from './features/chat/ChatPanel'
import { Dashboard } from './features/dashboard/Dashboard'
import { DocumentsPanel } from './features/documents/DocumentsPanel'
import { GraphPanel } from './features/graph/GraphPanel'
import { MemoryManager } from './features/memory/MemoryManager'
import { RepositoryPanel } from './features/repositories/RepositoryPanel'
import { SettingsPanel } from './features/settings/SettingsPanel'
import { TimelinePanel } from './features/timeline/TimelinePanel'

const emptyGraph: GraphPreview = { nodes: [], edges: [] }

function App() {
  const [activeView, setActiveView] = useState<ViewKey>('dashboard')
  const [dataset, setDataset] = useState('codeatlas:default')
  const [activities, setActivities] = useState<Activity[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [graph, setGraph] = useState<GraphPreview>(emptyGraph)

  const refresh = useCallback(async () => {
    const [activityResponse, graphResponse] = await Promise.all([api.activity(), api.graph()])
    setActivities(activityResponse.activities)
    setJobs(activityResponse.jobs)
    setGraph(graphResponse)
  }, [])

  useEffect(() => {
    const initialRefresh = window.setTimeout(() => void refresh(), 0)
    const timer = window.setInterval(() => void refresh(), 3500)
    return () => {
      window.clearTimeout(initialRefresh)
      window.clearInterval(timer)
    }
  }, [refresh])

  function onJobCreated() {
    void refresh()
    setActiveView('timeline')
  }

  const view = {
    dashboard: <Dashboard activities={activities} jobs={jobs} graph={graph} />,
    repositories: <RepositoryPanel onJobCreated={onJobCreated} />,
    graph: <GraphPanel graph={graph} />,
    timeline: <TimelinePanel activities={activities} jobs={jobs} />,
    chat: <ChatPanel dataset={dataset} onRefresh={refresh} />,
    documents: <DocumentsPanel dataset={dataset} onDatasetChange={setDataset} onJobCreated={onJobCreated} />,
    memory: <MemoryManager dataset={dataset} onRefresh={refresh} />,
    settings: <SettingsPanel dataset={dataset} onDatasetChange={setDataset} />,
  } satisfies Record<ViewKey, ReactNode>

  return (
    <AppShell activeView={activeView} onChangeView={setActiveView}>
      {view[activeView]}
    </AppShell>
  )
}

export default App
