import { useState } from 'react'
import { GitBranch, PlugZap } from 'lucide-react'
import { Panel } from '../../components/Panel'
import { api } from '../../services/api'

type Props = {
  onJobCreated: (id: string) => void
}

export function RepositoryPanel({ onJobCreated }: Props) {
  const [url, setUrl] = useState('https://github.com/openai/codex')
  const [dataset, setDataset] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit(event: React.FormEvent) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const response = await api.connectRepository({ url, dataset: dataset || undefined })
      onJobCreated(response.job_id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Repository connection failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Panel title="Connect Public Repository" eyebrow="GitHub ingestion">
      <form className="stack-form" onSubmit={submit}>
        <label>
          Repository URL
          <div className="input-icon">
            <GitBranch size={16} />
            <input value={url} onChange={(event) => setUrl(event.target.value)} placeholder="https://github.com/owner/repo" />
          </div>
        </label>
        <label>
          Dataset override
          <input value={dataset} onChange={(event) => setDataset(event.target.value)} placeholder="codeatlas:owner-repo" />
        </label>
        {error ? <div className="form-error">{error}</div> : null}
        <button className="primary-button" type="submit" disabled={loading}>
          <PlugZap size={16} />
          <span>{loading ? 'Connecting...' : 'Connect repository'}</span>
        </button>
      </form>
    </Panel>
  )
}
