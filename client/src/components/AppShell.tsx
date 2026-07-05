import { motion } from 'framer-motion'
import { BrainCircuit, Command, Sparkles } from 'lucide-react'
import { navigationItems } from '../data/navigation'
import type { ViewKey } from '../types'

type Props = {
  activeView: ViewKey
  onChangeView: (view: ViewKey) => void
  children: React.ReactNode
}

export function AppShell({ activeView, onChangeView, children }: Props) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <BrainCircuit size={22} />
          </div>
          <div>
            <strong>CodeAtlas</strong>
            <span>Project Memory Engine</span>
          </div>
        </div>

        <nav className="nav-list" aria-label="Primary navigation">
          {navigationItems.map((item) => {
            const Icon = item.icon
            const active = activeView === item.key
            return (
              <button
                key={item.key}
                type="button"
                className={active ? 'nav-item active' : 'nav-item'}
                onClick={() => onChangeView(item.key)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            )
          })}
        </nav>

        <div className="sidebar-footer">
          <Sparkles size={16} />
          <span>Cognee lifecycle online</span>
        </div>
      </aside>

      <main className="main-surface">
        <header className="topbar">
          <div>
            <p className="eyebrow">Remember / Recall / Improve / Forget</p>
            <h1>Project intelligence command center</h1>
          </div>
          <div className="command-chip">
            <Command size={16} />
            <span>Gemini + Cognee</span>
          </div>
        </header>

        <motion.div
          className="view-stage"
          key={activeView}
          initial={{ opacity: 0, transform: 'translateY(8px)' }}
          animate={{ opacity: 1, transform: 'translateY(0)' }}
          transition={{ duration: 0.18, ease: [0.23, 1, 0.32, 1] }}
        >
          {children}
        </motion.div>
      </main>
    </div>
  )
}
