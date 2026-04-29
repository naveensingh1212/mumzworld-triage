const teamStyles = {
  logistics: 'bg-blue-100 text-blue-800',
  finance: 'bg-emerald-100 text-emerald-800',
  quality_control: 'bg-purple-100 text-purple-800',
  customer_success: 'bg-pink-100 text-pink-800',
  escalation: 'bg-red-100 text-red-800',
}

const teamDescriptions = {
  logistics: 'Route to logistics for shipping, tracking, and delivery follow-up.',
  finance: 'Route to finance for refunds, charges, and payment investigation.',
  quality_control: 'Route to quality control for defective, damaged, or unsafe items.',
  customer_success: 'Route to customer success for order help and service recovery.',
  escalation: 'Route to escalation for unclear, risky, or sensitive cases.',
}

function prettyLabel(value) {
  return String(value || '').replaceAll('_', ' ')
}

export default function RoutingInfo({ primaryTeam, escalate }) {
  const team = primaryTeam || 'escalation'

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4">
      <p className="mb-3 text-sm font-semibold uppercase text-slate-500">
        Routing
      </p>

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap items-center gap-2">
          <span
            className={`rounded-full px-3 py-1 text-sm font-bold capitalize ${
              teamStyles[team] || teamStyles.escalation
            }`}
          >
            {prettyLabel(team)}
          </span>
          <span
            className={`rounded-full px-3 py-1 text-sm font-bold ${
              escalate ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'
            }`}
          >
            Escalate: {escalate ? 'Yes' : 'No'}
          </span>
        </div>
      </div>

      <p className="mt-3 text-sm leading-6 text-slate-600">
        {teamDescriptions[team] || teamDescriptions.escalation}
        {escalate
          ? ' This case should be reviewed with priority by a senior support owner.'
          : ' This case can follow the standard support queue.'}
      </p>
    </div>
  )
}
