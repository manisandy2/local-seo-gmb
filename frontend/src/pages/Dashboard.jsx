import {
  Activity,
  ArrowUpRight,
  Building2,
  Eye,
  MessageSquare,
  Star,
} from 'lucide-react'

import StatCard from '../components/dashboard/StatCard'
import RecentActivity from '../components/dashboard/RecentActivity'
import AIRecommendations from '../components/dashboard/AIRecommendations'

export default function Dashboard() {
  return (
    <div className="mx-auto max-w-7xl space-y-7">
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm text-slate-500">Wednesday, December 10, 2026 · Demo workspace</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Dashboard Overview
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Monitor your local business performance and growth opportunities.
          </p>
        </div>

        <button
          type="button"
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700"
        >
          <Activity size={17} />
          View performance
        </button>
      </section>

      <section className="flex flex-wrap items-center gap-3 rounded-xl border border-blue-100 bg-blue-50/70 px-4 py-3">
        <span className="rounded-md bg-blue-100 px-2 py-1 text-[10px] font-bold uppercase tracking-wide text-blue-700">
          Demo data
        </span>
        <p className="text-xs leading-5 text-blue-800">
          These figures are illustrative sample data. No live Google Business Profile data is connected.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Business Locations"
          value="12"
          change="+2"
          description="sample locations"
          icon={Building2}
          color="blue"
        />

        <StatCard
          title="Customer Reviews"
          value="1,284"
          change="+8.4%"
          description="sample comparison"
          icon={MessageSquare}
          color="green"
        />

        <StatCard
          title="Average Rating"
          value="4.8"
          change="+0.2"
          description="sample rating change"
          icon={Star}
          color="orange"
        />

        <StatCard
          title="Search Visibility"
          value="76%"
          change="+5.2%"
          description="sample visibility"
          icon={Eye}
          color="violet"
        />
      </section>

      <section className="grid gap-5 xl:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5 xl:col-span-2">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="font-semibold text-slate-900">Performance Overview</h2>
              <p className="mt-1 text-xs text-slate-400">Illustrative monthly metrics</p>
            </div>

            <select
              aria-label="Performance time range"
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-600 outline-none"
              defaultValue="30"
            >
              <option value="7">Last 7 days</option>
              <option value="30">Last 30 days</option>
              <option value="90">Last 90 days</option>
            </select>
          </div>

          <div className="mt-7 grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs text-slate-500">Profile interactions</p>
              <div className="mt-2 flex items-center gap-2">
                <span className="text-2xl font-bold text-slate-900">8,492</span>
                <ArrowUpRight className="text-emerald-600" size={18} />
              </div>
              <p className="mt-1 text-xs text-emerald-600">+12.8% sample change</p>
            </div>

            <div>
              <p className="text-xs text-slate-500">Website clicks</p>
              <div className="mt-2 flex items-center gap-2">
                <span className="text-2xl font-bold text-slate-900">2,184</span>
                <ArrowUpRight className="text-emerald-600" size={18} />
              </div>
              <p className="mt-1 text-xs text-emerald-600">+8.3% sample change</p>
            </div>
          </div>

          <div className="mt-8">
            <div className="flex h-40 items-end gap-2 border-b border-slate-100 pb-2 sm:gap-4">
              {[38, 52, 44, 67, 58, 75, 63, 85, 70, 92, 78, 100].map((height, index) => (
                <div key={index} className="flex h-full flex-1 items-end">
                  <div
                    className="w-full rounded-t-md bg-brand-500/80 transition hover:bg-brand-600"
                    style={{ height: `${height}%` }}
                    title={`Sample period ${index + 1}`}
                  />
                </div>
              ))}
            </div>

            <div className="mt-3 flex justify-between text-[10px] text-slate-400">
              <span>Period 1</span>
              <span>Period 4</span>
              <span>Period 8</span>
              <span>Period 12</span>
            </div>
          </div>

          <p className="mt-4 text-[10px] text-slate-400">
            Sample visualization only. Replace with verified provider metrics when integrated.
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="font-semibold text-slate-900">SEO Health</h2>
          <p className="mt-1 text-xs text-slate-400">Illustrative audit score</p>

          <div className="flex flex-col items-center py-7">
            <div className="relative flex h-36 w-36 items-center justify-center rounded-full border-[12px] border-emerald-100">
              <div className="absolute inset-[-12px] rounded-full border-[12px] border-transparent border-t-emerald-500 border-r-emerald-500 border-b-emerald-500 rotate-[-35deg]" />
              <div className="text-center">
                <p className="text-4xl font-bold text-slate-900">82</p>
                <p className="text-xs text-slate-400">out of 100</p>
              </div>
            </div>

            <span className="mt-5 rounded-full bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-emerald-700">
              Good · Sample score
            </span>
          </div>

          <div className="space-y-3 border-t border-slate-100 pt-4">
            <div className="flex justify-between text-sm">
              <span className="text-slate-500">Profile completeness</span>
              <span className="font-semibold text-slate-800">90%</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-slate-500">Website SEO</span>
              <span className="font-semibold text-slate-800">78%</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-slate-500">Review health</span>
              <span className="font-semibold text-slate-800">85%</span>
            </div>
          </div>
        </div>
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <RecentActivity />
        <AIRecommendations />
      </section>
    </div>
  )
}
