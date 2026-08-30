import type { KPISummary } from '../../types'
import ConfidenceBadge from '../shared/ConfidenceBadge'

function changeColor(pct: number | null) {
  if (pct == null) return 'text-[#555]'
  if (pct > 0) return 'text-emerald-400'
  if (pct < 0) return 'text-red-400'
  return 'text-[#555]'
}

function formatValue(val: number | null, kpiId: string) {
  if (val == null) return '\u2014'
  if (kpiId === 'conversion_rate') return `${(val * 100).toFixed(1)}%`
  if (kpiId === 'aov' || kpiId === 'revenue' || kpiId === 'gross_margin')
    return `$${val.toLocaleString(undefined, { maximumFractionDigits: 0 })}`
  return val.toLocaleString(undefined, { maximumFractionDigits: 0 })
}

interface Props {
  kpi: KPISummary
  onClick?: () => void
}

export default function KPICard({ kpi, onClick }: Props) {
  return (
    <button
      onClick={onClick}
      className={`border bg-[#0a0a0a] p-5 text-left transition-colors hover:bg-[#111] ${
        kpi.is_anomaly ? 'border-red-900' : 'border-[#1a1a1a]'
      }`}
    >
      <div className="flex items-start justify-between">
        <p className="text-xs font-bold uppercase tracking-wider text-[#666]">{kpi.display_name}</p>
        <ConfidenceBadge score={kpi.confidence_score} />
      </div>
      <p className="mt-3 text-3xl font-black text-white">
        {formatValue(kpi.latest_value, kpi.kpi_id)}
      </p>
      <div className="mt-2 flex items-center gap-2">
        {kpi.pct_change != null && (
          <span className={`text-sm font-bold ${changeColor(kpi.pct_change)}`}>
            {kpi.pct_change > 0 ? '+' : ''}{kpi.pct_change.toFixed(1)}%
          </span>
        )}
        {kpi.is_anomaly && (
          <span className="bg-red-900/40 px-2 py-0.5 text-xs font-bold text-red-400">
            Anomaly
          </span>
        )}
      </div>
    </button>
  )
}
