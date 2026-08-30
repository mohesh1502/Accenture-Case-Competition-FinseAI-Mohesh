import type { DriverRow } from '../../types'

export default function SegmentHeatmap({ drivers }: { drivers: DriverRow[] }) {
  const dimensions = [...new Set(drivers.map((d) => d.driver_dimension))]

  if (dimensions.length === 0) return null

  return (
    <div className="border border-[#1a1a1a]">
      <div className="border-b border-[#1a1a1a] bg-[#0a0a0a] px-5 py-3">
        <h4 className="text-sm font-black text-white">Segment Impact</h4>
      </div>
      <div className="space-y-4 bg-black p-4">
        {dimensions.map((dim) => {
          const items = drivers.filter((d) => d.driver_dimension === dim)
          return (
            <div key={dim}>
              <p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#555]">{dim}</p>
              <div className="flex flex-wrap gap-1">
                {items.map((d) => {
                  const intensity = Math.min(Math.abs(d.contribution_pct) / 20, 1)
                  const bg = d.contribution_pct < 0
                    ? `rgba(239,68,68,${0.15 + intensity * 0.5})`
                    : `rgba(16,185,129,${0.15 + intensity * 0.5})`
                  return (
                    <div
                      key={d.id}
                      className="px-2 py-1 text-xs"
                      style={{ backgroundColor: bg }}
                      title={`${d.contribution_pct.toFixed(1)}%`}
                    >
                      <span className="font-bold text-white">{d.driver_value}</span>
                      <span className="ml-1 text-white/60">{d.contribution_pct.toFixed(1)}%</span>
                    </div>
                  )
                })}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
