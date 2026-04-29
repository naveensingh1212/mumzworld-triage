const urgencyStyles = {
  critical: {
    label: 'Critical',
    className: 'bg-[#FF6B6B] text-white',
  },
  high: {
    label: 'High',
    className: 'bg-[#FFA500] text-slate-950',
  },
  medium: {
    label: 'Medium',
    className: 'bg-[#4A90E2] text-white',
  },
  low: {
    label: 'Low',
    className: 'bg-[#51CF66] text-slate-950',
  },
}

function prettyLabel(value) {
  return String(value || '').replaceAll('_', ' ')
}

export default function UrgencyBadge({ urgency, sentiment, confidence }) {
  const normalizedUrgency = urgency || 'low'
  const style = urgencyStyles[normalizedUrgency] || urgencyStyles.low
  const confidencePercent = Math.max(
    0,
    Math.min(100, Math.round(Number(confidence || 0) * 100)),
  )

  return (
    <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
      <div className="flex flex-wrap items-center gap-3">
        <span
          className={`rounded-full px-3 py-1 text-sm font-bold uppercase ${style.className}`}
        >
          {style.label}
        </span>
        <span className="text-sm font-semibold capitalize text-slate-700">
          Sentiment: {prettyLabel(sentiment || 'neutral')}
        </span>
      </div>

      <div className="mt-4">
        <div className="mb-2 flex items-center justify-between text-sm">
          <span className="font-semibold text-slate-600">Confidence</span>
          <span className="font-bold text-slate-900">{confidencePercent}%</span>
        </div>
        <div className="h-2.5 overflow-hidden rounded-full bg-slate-200">
          <div
            className="h-full rounded-full bg-[#E91E63] transition-all"
            style={{ width: `${confidencePercent}%` }}
          />
        </div>
      </div>
    </div>
  )
}
