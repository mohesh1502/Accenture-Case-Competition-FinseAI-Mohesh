import type { DataSourceInfo } from '../../types'

export default function FreshnessGauge({ sources }: { sources: DataSourceInfo[] }) {
  return (
    <div className="space-y-3">
      {sources.map((s) => {
        const pct = s.sla_minutes > 0 ? Math.min((s.staleness_minutes ?? 0) / s.sla_minutes, 2) : 0
        const isStale = s.is_stale

        return (
          <div key={s.source_name} className="border border-[#1a1a1a] bg-[#0a0a0a] p-3">
            <div className="flex items-center justify-between">
              <span className="text-sm font-bold text-white">{s.source_name}</span>
              <span className={`px-2 py-0.5 text-xs font-bold uppercase tracking-wide ${isStale ? 'bg-red-900/30 text-red-400' : 'bg-green-900/30 text-green-400'}`}>
                {isStale ? 'STALE' : 'FRESH'}
              </span>
            </div>
            <div className="mt-2 h-1 overflow-hidden bg-[#1a1a1a]">
              <div
                className={`h-full transition-all ${isStale ? 'bg-red-500' : 'bg-green-500'}`}
                style={{ width: `${Math.min(pct * 50, 100)}%` }}
              />
            </div>
            <div className="mt-1 flex justify-between text-xs text-[#555]">
              <span>Age: {s.staleness_minutes?.toFixed(0) ?? '?'} min</span>
              <span>SLA: {s.sla_minutes} min</span>
              <span>Null rate: {s.null_rate_pct.toFixed(1)}%</span>
            </div>
          </div>
        )
      })}
    </div>
  )
}
