import { Clock3 } from 'lucide-react'
import { Panel } from '../../components/Panel'
import { StatusPill } from '../../components/StatusPill'
import type { Activity, Job } from '../../types'

type Props = {
  activities: Activity[]
  jobs: Job[]
}

export function TimelinePanel({ activities, jobs }: Props) {
  return (
    <Panel title="Memory Timeline" eyebrow="Live activity">
      <div className="timeline">
        {jobs.slice(0, 4).map((job) => (
          <div className="timeline-item" key={job.id}>
            <div className="timeline-dot">
              <Clock3 size={14} />
            </div>
            <div>
              <div className="timeline-row">
                <strong>{job.title}</strong>
                <StatusPill status={job.status} />
              </div>
              <p>{job.detail || job.kind}</p>
              <div className="progress-track">
                <span style={{ width: `${job.progress}%` }} />
              </div>
            </div>
          </div>
        ))}

        {activities.map((activity) => (
          <div className="timeline-item" key={activity.id}>
            <div className="timeline-dot soft">
              <Clock3 size={14} />
            </div>
            <div>
              <div className="timeline-row">
                <strong>{activity.title}</strong>
                <StatusPill status={activity.status} />
              </div>
              <p>{activity.detail}</p>
              <small>{activity.dataset}</small>
            </div>
          </div>
        ))}

        {!activities.length && !jobs.length ? (
          <div className="empty-state">New memory events will appear here as ingestion jobs run.</div>
        ) : null}
      </div>
    </Panel>
  )
}
