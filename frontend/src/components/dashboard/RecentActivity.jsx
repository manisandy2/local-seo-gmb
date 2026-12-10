import {
  MessageSquare,
  MapPin,
  FileText,
  Sparkles,
} from 'lucide-react'

const activities = [
  {
    title: 'New customer review received',
    detail: 'Demo Business · 5-star review',
    time: '2 hours ago',
    icon: MessageSquare,
    color: 'bg-emerald-50 text-emerald-600',
  },
  {
    title: 'Business profile updated',
    detail: 'Demo Business · Profile information',
    time: '5 hours ago',
    icon: MapPin,
    color: 'bg-blue-50 text-blue-600',
  },
  {
    title: 'SEO audit completed',
    detail: 'Demo Business · 3 recommendations',
    time: 'Yesterday',
    icon: FileText,
    color: 'bg-violet-50 text-violet-600',
  },
  {
    title: 'AI content draft created',
    detail: 'Demo Business · Google Post',
    time: 'Yesterday',
    icon: Sparkles,
    color: 'bg-orange-50 text-orange-600',
  },
]

export default function RecentActivity() {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5">
      <div className="mb-5 flex items-center justify-between">
        <h2 className="font-semibold text-slate-900">Recent Activity</h2>
        <span className="text-xs text-slate-400">Demo activity</span>
      </div>

      <div className="space-y-5">
        {activities.map((activity) => {
          const Icon = activity.icon

          return (
            <div key={activity.title} className="flex gap-3">
              <div className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ${activity.color}`}>
                <Icon size={19} />
              </div>

              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-slate-800">
                  {activity.title}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  {activity.detail}
                </p>
                <p className="mt-1 text-xs text-slate-400">{activity.time}</p>
              </div>
            </div>
          )
        })}
      </div>
    </section>
  )
}
