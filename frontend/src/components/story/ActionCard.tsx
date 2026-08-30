import type { ActionItem } from '../../types'
import MethodBadge from '../shared/MethodBadge'

const PRIORITY_COLORS: Record<string, string> = {
  immediate: 'border-l-red-500',
  short_term: 'border-l-yellow-500',
  strategic: 'border-l-[#a100ff]',
}

export default function ActionCard({ action }: { action: ActionItem }) {
  return (
    <div className={`border border-[#1a1a1a] border-l-4 bg-[#0a0a0a] p-4 ${PRIORITY_COLORS[action.action_type] ?? ''}`}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-bold text-white">{action.action_text}</p>
          <p className="mt-1 text-xs text-[#555]">
            Lever: {action.lever} — Owner: {action.owner_role}
          </p>
        </div>
        <MethodBadge method={action.generated_by} />
      </div>
      {action.monitoring_kpis.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1">
          {action.monitoring_kpis.map((k) => (
            <span key={k} className="bg-[#1a1a1a] px-1.5 py-0.5 text-xs text-[#888]">
              {k}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}
