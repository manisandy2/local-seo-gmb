import { ArrowRight, Sparkles } from 'lucide-react'

const recommendations = [
  {
    priority: 'High priority',
    title: 'Complete your business profile',
    description: 'Add missing business information to improve profile completeness.',
    color: 'bg-red-50 text-red-600',
  },
  {
    priority: 'Medium priority',
    title: 'Respond to customer reviews',
    description: 'Review pending customer feedback and prepare appropriate responses.',
    color: 'bg-amber-50 text-amber-700',
  },
  {
    priority: 'Opportunity',
    title: 'Improve local keyword coverage',
    description: 'Review your target services and location-specific keywords.',
    color: 'bg-blue-50 text-blue-600',
  },
]

export default function AIRecommendations() {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5">
      <div className="mb-5 flex items-center gap-3">
        <div className="rounded-lg bg-violet-100 p-2 text-violet-600">
          <Sparkles size={19} />
        </div>

        <div>
          <h2 className="font-semibold text-slate-900">AI Recommendations</h2>
          <p className="text-xs text-slate-400">Illustrative suggestions · Not AI-generated</p>
        </div>
      </div>

      <div className="space-y-4">
        {recommendations.map((item) => (
          <article key={item.title} className="rounded-lg border border-slate-100 p-4">
            <span className={`inline-flex rounded-md px-2 py-1 text-[10px] font-semibold ${item.color}`}>
              {item.priority}
            </span>

            <h3 className="mt-3 text-sm font-semibold text-slate-800">
              {item.title}
            </h3>

            <p className="mt-1 text-xs leading-5 text-slate-500">
              {item.description}
            </p>

            <button
              type="button"
              className="mt-3 flex items-center gap-1 text-xs font-semibold text-brand-600 hover:text-brand-700"
            >
              View recommendation <ArrowRight size={14} />
            </button>
          </article>
        ))}
      </div>
    </section>
  )
}
