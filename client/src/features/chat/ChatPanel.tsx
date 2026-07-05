import { useState } from 'react'
import { Bot, Send, UserRound } from 'lucide-react'
import { api } from '../../services/api'

type Message = {
  role: 'user' | 'assistant'
  content: string
}

type Props = {
  dataset: string
  onRefresh: () => void
}

export function ChatPanel({ dataset, onRefresh }: Props) {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: 'Ask about architecture, repositories, docs, commits, or decisions already remembered by CodeAtlas.',
    },
  ])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function submit(event: React.FormEvent) {
    event.preventDefault()
    if (!question.trim()) return
    const nextQuestion = question.trim()
    setQuestion('')
    setError('')
    setMessages((current) => [...current, { role: 'user', content: nextQuestion }])
    setLoading(true)
    try {
      const response = await api.recall({ question: nextQuestion, dataset })
      setMessages((current) => [...current, { role: 'assistant', content: response.answer }])
      onRefresh()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Recall failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="chat-panel">
      <div className="chat-thread">
        {messages.map((message, index) => (
          <article className={`chat-message ${message.role}`} key={`${message.role}-${index}`}>
            <div className="avatar">{message.role === 'assistant' ? <Bot size={16} /> : <UserRound size={16} />}</div>
            <p>{message.content}</p>
          </article>
        ))}
        {loading ? <div className="thinking">Recalling graph memory...</div> : null}
        {error ? <div className="form-error">{error}</div> : null}
      </div>
      <form className="chat-form" onSubmit={submit}>
        <input value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Where is auth implemented?" />
        <button className="primary-button" type="submit" disabled={loading}>
          <Send size={16} />
          <span>Ask</span>
        </button>
      </form>
    </section>
  )
}
