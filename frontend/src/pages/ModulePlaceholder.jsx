import { Construction } from 'lucide-react'

export default function ModulePlaceholder({ title, description }) {
  return (
    <section className="flex min-h-[60vh] items-center justify-center">
      <div className="max-w-md text-center">
        <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-brand-100 text-brand-600">
          <Construction size={30} />
        </div>

        <h1 className="text-2xl font-bold text-slate-900">{title}</h1>

        <p className="mt-3 text-sm leading-6 text-slate-500">
          {description || 'This module will be implemented in a future development step.'}
        </p>

        <p className="mt-5 text-xs font-medium text-brand-600">
          LocalSEO AI · Development Preview
        </p>
      </div>
    </section>
  )
}
