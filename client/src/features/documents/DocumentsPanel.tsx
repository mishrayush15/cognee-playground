import { useState } from 'react'
import { FileUp, Globe2, ImageUp, NotebookPen } from 'lucide-react'
import { Panel } from '../../components/Panel'
import { api } from '../../services/api'

type Props = {
  dataset: string
  onDatasetChange: (dataset: string) => void
  onJobCreated: (id: string) => void
}

export function DocumentsPanel({ dataset, onDatasetChange, onJobCreated }: Props) {
  const [noteTitle, setNoteTitle] = useState('Architecture note')
  const [note, setNote] = useState('')
  const [website, setWebsite] = useState('')
  const [error, setError] = useState('')

  async function run(action: () => Promise<{ job_id: string }>) {
    setError('')
    try {
      const response = await action()
      onJobCreated(response.job_id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ingestion failed')
    }
  }

  return (
    <div className="document-grid">
      <Panel title="Remember Notes" eyebrow="Manual memory">
        <form
          className="stack-form"
          onSubmit={(event) => {
            event.preventDefault()
            void run(() => api.rememberNote({ title: noteTitle, content: note, dataset }))
          }}
        >
          <label>
            Dataset
            <input value={dataset} onChange={(event) => onDatasetChange(event.target.value)} />
          </label>
          <label>
            Title
            <input value={noteTitle} onChange={(event) => setNoteTitle(event.target.value)} />
          </label>
          <label>
            Note
            <textarea value={note} onChange={(event) => setNote(event.target.value)} placeholder="Paste architectural context, decisions, or implementation notes." />
          </label>
          <button className="primary-button" type="submit" disabled={!note.trim()}>
            <NotebookPen size={16} />
            <span>Remember note</span>
          </button>
        </form>
      </Panel>

      <Panel title="Upload Sources" eyebrow="Files and screenshots">
        <div className="upload-stack">
          <label className="upload-drop">
            <FileUp size={20} />
            <span>Markdown, TXT, PDF, DOCX</span>
            <input
              type="file"
              accept=".md,.markdown,.txt,.pdf,.docx"
              onChange={(event) => {
                const file = event.target.files?.[0]
                if (file) void run(() => api.uploadDocument(file, dataset))
              }}
            />
          </label>
          <label className="upload-drop accent">
            <ImageUp size={20} />
            <span>Screenshot OCR with Gemini</span>
            <input
              type="file"
              accept="image/png,image/jpeg,image/webp"
              onChange={(event) => {
                const file = event.target.files?.[0]
                if (file) void run(() => api.uploadImage(file, dataset))
              }}
            />
          </label>
        </div>
      </Panel>

      <Panel title="Learn Website" eyebrow="URL ingestion">
        <form
          className="stack-form"
          onSubmit={(event) => {
            event.preventDefault()
            void run(() => api.rememberWebsite({ url: website, dataset }))
          }}
        >
          <label>
            URL
            <input value={website} onChange={(event) => setWebsite(event.target.value)} placeholder="https://docs.example.com/architecture" />
          </label>
          {error ? <div className="form-error">{error}</div> : null}
          <button className="primary-button" type="submit" disabled={!website.trim()}>
            <Globe2 size={16} />
            <span>Remember website</span>
          </button>
        </form>
      </Panel>
    </div>
  )
}
