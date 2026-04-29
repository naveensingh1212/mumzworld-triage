import ResponseTabs from './ResponseTabs.jsx'
import RoutingInfo from './RoutingInfo.jsx'
import UrgencyBadge from './UrgencyBadge.jsx'

function prettyLabel(value) {
  return String(value || '').replaceAll('_', ' ')
}

export default function ResultCard({ result, loading, error }) {
  if (loading) {
    return (
      <section className="flex min-h-[420px] items-center justify-center rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <div className="text-center">
          <div className="mx-auto mb-4 h-10 w-10 animate-spin rounded-full border-4 border-pink-100 border-t-[#E91E63]" />
          <p className="font-semibold text-slate-700">Analyzing email...</p>
        </div>
      </section>
    )
  }

  if (error && !result) {
    return (
      <section className="rounded-lg border border-red-200 bg-red-50 p-6 shadow-sm">
        <p className="mb-2 text-sm font-semibold uppercase text-red-700">Error</p>
        <h2 className="mb-2 text-xl font-bold text-red-900">Analysis failed</h2>
        <p className="text-red-800">{error}</p>
      </section>
    )
  }

  if (!result) {
    return (
      <section className="flex min-h-[420px] items-center justify-center rounded-lg border border-slate-200 bg-white p-6 text-center shadow-sm">
        <div>
          <p className="mb-2 text-sm font-semibold uppercase text-[#E91E63]">
            Classification
          </p>
          <h2 className="text-2xl font-bold text-slate-900">No analysis yet</h2>
          <p className="mt-2 text-slate-500">
            Paste an email and classify it to see the triage result.
          </p>
        </div>
      </section>
    )
  }

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      {error ? (
        <div className="mb-5 rounded-lg border border-amber-200 bg-amber-50 p-4 text-amber-800">
          <p className="text-sm font-semibold">Using fallback data</p>
          <p className="mt-1 text-sm">{error}</p>
        </div>
      ) : null}

      <div className="mb-5 flex flex-col gap-3 border-b border-slate-100 pb-5 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase text-[#E91E63]">
            Classification
          </p>
          <h2 className="mt-1 text-2xl font-bold capitalize text-slate-900">
            {prettyLabel(result.category)}
          </h2>
        </div>
        <UrgencyBadge
          confidence={result.confidence}
          sentiment={result.sentiment}
          urgency={result.urgency}
        />
      </div>

      <div className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-3">
        <div className="rounded-lg bg-slate-50 p-4">
          <p className="text-xs font-semibold uppercase text-slate-500">
            Subcategory
          </p>
          <p className="mt-1 font-bold capitalize text-slate-900">
            {prettyLabel(result.subcategory)}
          </p>
        </div>

        <div className="rounded-lg bg-slate-50 p-4">
          <p className="text-xs font-semibold uppercase text-slate-500">
            Sentiment
          </p>
          <p className="mt-1 font-bold capitalize text-slate-900">
            {prettyLabel(result.sentiment)}
          </p>
        </div>

        <div className="rounded-lg bg-slate-50 p-4">
          <p className="text-xs font-semibold uppercase text-slate-500">
            Confidence
          </p>
          <p className="mt-1 font-bold text-slate-900">
            {Math.round(Number(result.confidence || 0) * 100)}%
          </p>
        </div>
      </div>

      {result.reasoning ? (
        <div className="mb-5 rounded-lg border border-slate-200 p-4">
          <p className="mb-2 text-xs font-semibold uppercase text-slate-500">
            Reasoning
          </p>
          <p className="text-slate-700">{result.reasoning}</p>
        </div>
      ) : null}

      <div className="space-y-5">
        <RoutingInfo
          escalate={result.route_escalate}
          primaryTeam={result.route_primary}
        />
        <ResponseTabs
          responseAr={result.response_ar}
          responseEn={result.response_en}
        />
      </div>
    </section>
  )
}
