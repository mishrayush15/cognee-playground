import { Boxes, DatabaseZap, FileText, GitBranch } from 'lucide-react'
import { MetricCard } from '../../components/MetricCard'
import { Panel } from '../../components/Panel'
import type { Activity, GraphPreview, Job } from '../../types'
import { GraphPanel } from '../graph/GraphPanel'
import { TimelinePanel } from '../timeline/TimelinePanel'

type Props = {
  activities: Activity[]
  jobs: Job[]
  graph: GraphPreview
}

export function Dashboard({ activities, jobs, graph }: Props) {
  const completedJobs = jobs.filter((job) => job.status === 'completed').length
  const runningJobs = jobs.filter((job) => job.status === 'running' || job.status === 'queued').length

  return (
    <div className="dashboard-grid">
      <div className="metric-grid">
        <MetricCard label="Memories" value={String(completedJobs)} detail="completed ingestion jobs" icon={DatabaseZap} />
        <MetricCard label="Graph Nodes" value={String(graph.nodes.length)} detail="preview relationships" icon={Boxes} />
        <MetricCard label="Repositories" value={String(activities.filter((item) => item.type === 'repository').length)} detail="public repos connected" icon={GitBranch} />
        <MetricCard label="Active Jobs" value={String(runningJobs)} detail="queued or running now" icon={FileText} />
      </div>

      <div className="dashboard-main">
        <GraphPanel graph={graph} />
        <TimelinePanel activities={activities.slice(0, 8)} jobs={jobs.slice(0, 4)} />
      </div>

      <Panel title="Memory Health" eyebrow="Lifecycle">
        <div className="health-strip">
          {['remember', 'recall', 'improve', 'forget'].map((step) => (
            <div key={step}>
              <span />
              <strong>{step}</strong>
              <p>{step === 'remember' ? 'ingest sources' : step === 'recall' ? 'answer questions' : step === 'improve' ? 'enrich graph' : 'remove outdated knowledge'}</p>
            </div>
          ))}
        </div>
      </Panel>
    </div>
  )
}
