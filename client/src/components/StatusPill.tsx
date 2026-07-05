import { clsx } from 'clsx'
import type { JobStatus } from '../types'

type Props = {
  status: JobStatus | 'success' | 'failed' | 'running'
}

export function StatusPill({ status }: Props) {
  return (
    <span
      className={clsx(
        'status-pill',
        status === 'completed' || status === 'success'
          ? 'status-success'
          : status === 'failed'
            ? 'status-failed'
            : 'status-running',
      )}
    >
      {status}
    </span>
  )
}
