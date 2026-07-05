import type { ReactNode } from 'react'

type Props = {
  title: string
  eyebrow?: string
  action?: ReactNode
  children: ReactNode
}

export function Panel({ title, eyebrow, action, children }: Props) {
  return (
    <section className="panel">
      <header className="panel-header">
        <div>
          {eyebrow ? <p className="eyebrow">{eyebrow}</p> : null}
          <h2>{title}</h2>
        </div>
        {action}
      </header>
      {children}
    </section>
  )
}
