import type { DriverRow } from '../../types'
import MethodBadge from '../shared/MethodBadge'

export default function DriverRankTable({ drivers }: { drivers: DriverRow[] }) {
  if (drivers.length === 0) {
    return (
      <div className="border border-[#1a1a1a] bg-[#0a0a0a] p-8 text-center">
        <p className="text-sm text-[#555]">No drivers found. Run the pipeline to generate analysis.</p>
      </div>
    )
  }

  return (
    <div className="border border-[#1a1a1a]">
      <div className="border-b border-[#1a1a1a] bg-[#0a0a0a] px-5 py-3">
        <h4 className="text-sm font-black text-white">Driver Rank Analysis</h4>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead>
            <tr className="border-b border-[#1a1a1a] bg-[#0a0a0a]">
              <th className="px-4 py-2.5 text-left text-xs font-bold uppercase tracking-wider text-[#555]">#</th>
              <th className="px-4 py-2.5 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Dimension</th>
              <th className="px-4 py-2.5 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Value</th>
              <th className="px-4 py-2.5 text-right text-xs font-bold uppercase tracking-wider text-[#555]">Contribution</th>
              <th className="px-4 py-2.5 text-center text-xs font-bold uppercase tracking-wider text-[#555]">Methods</th>
              <th className="px-4 py-2.5 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Method</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#111]">
            {drivers.map((d, i) => (
              <tr key={d.id} className="bg-black transition-colors hover:bg-[#0a0a0a]">
                <td className="px-4 py-3 text-[#555]">{i + 1}</td>
                <td className="px-4 py-3 font-bold text-white">{d.driver_dimension}</td>
                <td className="px-4 py-3 text-[#888]">{d.driver_value}</td>
                <td className={`px-4 py-3 text-right font-black ${d.contribution_pct < 0 ? 'text-red-400' : 'text-emerald-400'}`}>
                  {d.contribution_pct > 0 ? '+' : ''}{d.contribution_pct.toFixed(1)}%
                </td>
                <td className="px-4 py-3 text-center">
                  <span className="bg-[#a100ff]/15 px-2 py-0.5 text-xs font-bold text-[#a100ff]">{d.method_count}</span>
                </td>
                <td className="px-4 py-3">
                  <MethodBadge method={d.analysis_method} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
