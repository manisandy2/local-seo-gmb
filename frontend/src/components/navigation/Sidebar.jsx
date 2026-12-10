import { NavLink } from 'react-router-dom'
import {
  Activity,
  BarChart3,
  Bot,
  Building2,
  CalendarDays,
  FileText,
  Gauge,
  LayoutDashboard,
  MapPin,
  MessageSquare,
  Search,
  Settings,
  Sparkles,
  Target,
  Users,
  Wrench,
  X,
} from 'lucide-react'

const navigationGroups = [
  {
    label: 'WORKSPACE',
    items: [
      { label: 'Overview', path: '/', icon: LayoutDashboard },
      { label: 'Business Locations', path: '/locations', icon: MapPin },
      { label: 'Profile Manager', path: '/profile', icon: Building2 },
      { label: 'Services', path: '/services', icon: Wrench },
    ],
  },
  {
    label: 'GROWTH',
    items: [
      { label: 'Reviews', path: '/reviews', icon: MessageSquare },
      { label: 'Google Posts', path: '/posts', icon: CalendarDays },
      { label: 'Local SEO Audit', path: '/seo-audit', icon: Search },
      { label: 'Rank Tracking', path: '/rank-tracking', icon: Target },
      { label: 'Competitors', path: '/competitors', icon: Users },
      { label: 'Analytics', path: '/analytics', icon: BarChart3 },
    ],
  },
  {
    label: 'AI & AUTOMATION',
    items: [
      { label: 'AI Content Studio', path: '/content-studio', icon: Sparkles },
      { label: 'Automations', path: '/automations', icon: Bot },
      { label: 'Reports', path: '/reports', icon: FileText },
    ],
  },
]

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && (
        <button
          type="button"
          aria-label="Close navigation overlay"
          className="fixed inset-0 z-40 bg-slate-950/50 lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col bg-brand-950 text-white transition-transform duration-300 lg:translate-x-0 ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex h-20 items-center justify-between border-b border-white/10 px-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-500">
              <Activity size={23} />
            </div>

            <div>
              <p className="text-lg font-bold tracking-tight">LocalSEO AI</p>
              <p className="text-[11px] text-blue-200">Business Growth Platform</p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close sidebar"
            className="rounded-lg p-2 text-slate-300 hover:bg-white/10 lg:hidden"
          >
            <X size={19} />
          </button>
        </div>

        <div className="border-b border-white/10 px-4 py-4">
          <div className="flex items-center gap-3 rounded-xl bg-white/10 p-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-400/20 text-blue-200">
              <Gauge size={19} />
            </div>

            <div className="min-w-0">
              <p className="text-xs text-blue-200">Current workspace</p>
              <p className="truncate text-sm font-semibold">My Agency</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 space-y-7 overflow-y-auto px-3 py-5">
          {navigationGroups.map((group) => (
            <section key={group.label}>
              <h2 className="mb-3 px-3 text-[10px] font-bold tracking-[0.16em] text-slate-400">
                {group.label}
              </h2>

              <div className="space-y-1">
                {group.items.map(({ label, path, icon: Icon }) => (
                  <NavLink
                    key={path}
                    to={path}
                    end={path === '/'}
                    onClick={onClose}
                    className={({ isActive }) =>
                      `flex items-center gap-3 rounded-lg px-3 py-2.5 text-[13px] font-medium transition ${
                        isActive
                          ? 'bg-brand-600 text-white shadow-lg shadow-blue-950/30'
                          : 'text-slate-300 hover:bg-white/10 hover:text-white'
                      }`
                    }
                  >
                    <Icon size={18} strokeWidth={1.8} />
                    <span>{label}</span>
                  </NavLink>
                ))}
              </div>
            </section>
          ))}
        </nav>

        <div className="border-t border-white/10 p-3">
          <NavLink
            to="/settings"
            onClick={onClose}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-lg px-3 py-3 text-sm transition ${
                isActive
                  ? 'bg-white/10 text-white'
                  : 'text-slate-300 hover:bg-white/10 hover:text-white'
              }`
            }
          >
            <Settings size={18} />
            Settings
          </NavLink>

          <div className="mt-3 flex items-center gap-3 rounded-xl bg-white/5 p-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-blue-500 text-sm font-bold">
              MA
            </div>

            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold">Admin User</p>
              <p className="text-xs text-slate-400">Workspace Admin</p>
            </div>
          </div>
        </div>
      </aside>
    </>
  )
}
