import { ServerCog, ShieldCheck } from 'lucide-react'
import { Panel } from '../../components/Panel'
import { api } from '../../services/api'

type Props = {
  dataset: string
  onDatasetChange: (dataset: string) => void
}

export function SettingsPanel({ dataset, onDatasetChange }: Props) {
  return (
    <div className="settings-grid">
      <Panel title="Runtime" eyebrow="Local development">
        <div className="setting-row">
          <ServerCog size={18} />
          <div>
            <strong>API Base</strong>
            <span>{api.baseUrl}</span>
          </div>
        </div>
        <div className="setting-row">
          <ShieldCheck size={18} />
          <div>
            <strong>Memory engine</strong>
            <span>Cognee with Gemini LLM and embeddings from root .env</span>
          </div>
        </div>
      </Panel>
      <Panel title="Default Dataset" eyebrow="Project scope">
        <label className="stack-form">
          Dataset name
          <input value={dataset} onChange={(event) => onDatasetChange(event.target.value)} />
        </label>
      </Panel>
    </div>
  )
}
