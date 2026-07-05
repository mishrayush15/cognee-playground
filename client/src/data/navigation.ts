import {
  Bot,
  Boxes,
  Clock3,
  DatabaseZap,
  FileText,
  GitBranch,
  LayoutDashboard,
  Settings,
} from 'lucide-react'
import type { ViewKey } from '../types'

export const navigationItems: Array<{
  key: ViewKey
  label: string
  icon: typeof LayoutDashboard
}> = [
  { key: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { key: 'repositories', label: 'Repositories', icon: GitBranch },
  { key: 'graph', label: 'Knowledge Graph', icon: Boxes },
  { key: 'timeline', label: 'Timeline', icon: Clock3 },
  { key: 'chat', label: 'AI Chat', icon: Bot },
  { key: 'documents', label: 'Documents', icon: FileText },
  { key: 'memory', label: 'Memory Manager', icon: DatabaseZap },
  { key: 'settings', label: 'Settings', icon: Settings },
]
