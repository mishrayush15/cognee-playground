import { useState } from 'react'
import { DatabaseZap, Eraser, WandSparkles } from 'lucide-react'
import { Panel } from '../../components/Panel'
import { api } from '../../services/api'

type Props = {
  dataset: string
  onRefresh: () => void
}

export function MemoryManager({ dataset, onRefresh }: Props) {
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState('')

  async function improve() {
    setBusy('improve')
    setMessage('')
    try {
      await api.improve({ dataset, build_global_context_index: true })
      setMessage('Cognee improvement completed for this dataset.')
      onRefresh()
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Improve failed')
    } finally {
      setBusy('')
    }
  }

  async function forget() {
    setBusy('forget')
    setMessage('')
    try {
      await api.forget({ dataset, reason: 'Removed from Memory Manager' })
      setMessage('Forget request completed for this dataset.')
      onRefresh()
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Forget failed')
    } finally {
      setBusy('')
    }
  }

  return (
    <Panel title="Memory Manager" eyebrow="Lifecycle controls">
      <div className="manager-grid">
        <article>
          <DatabaseZap size={24} />
          <strong>{dataset}</strong>
          <p>Cognee owns persistent graph, vector, and semantic memory. CodeAtlas keeps live UI activity in process for this working slice.</p>
        </article>
        <button className="secondary-button" type="button" onClick={improve} disabled={Boolean(busy)}>
          <WandSparkles size={16} />
          <span>{busy === 'improve' ? 'Improving...' : 'Improve memory'}</span>
        </button>
        <button className="danger-button" type="button" onClick={forget} disabled={Boolean(busy)}>
          <Eraser size={16} />
          <span>{busy === 'forget' ? 'Forgetting...' : 'Forget dataset'}</span>
        </button>
      </div>
      {message ? <div className="notice">{message}</div> : null}
    </Panel>
  )
}
