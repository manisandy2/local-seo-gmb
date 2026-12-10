import { Navigate, Route, Routes } from 'react-router-dom'
import DashboardLayout from '../layouts/DashboardLayout'
import Dashboard from '../pages/Dashboard'
import ModulePlaceholder from '../pages/ModulePlaceholder'

const modules = [
  { path: 'locations', title: 'Business Locations' },
  { path: 'profile', title: 'Profile Manager' },
  { path: 'services', title: 'Services' },
  { path: 'reviews', title: 'Reviews' },
  { path: 'posts', title: 'Google Posts' },
  { path: 'seo-audit', title: 'Local SEO Audit' },
  { path: 'rank-tracking', title: 'Rank Tracking' },
  { path: 'competitors', title: 'Competitors' },
  { path: 'analytics', title: 'Analytics' },
  { path: 'content-studio', title: 'AI Content Studio' },
  { path: 'automations', title: 'Automations' },
  { path: 'reports', title: 'Reports' },
  { path: 'settings', title: 'Settings' },
]

export default function AppRoutes() {
  return (
    <Routes>
      <Route element={<DashboardLayout />}>
        <Route index element={<Dashboard />} />

        {modules.map(({ path, title }) => (
          <Route
            key={path}
            path={path}
            element={<ModulePlaceholder title={title} />}
          />
        ))}

        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
