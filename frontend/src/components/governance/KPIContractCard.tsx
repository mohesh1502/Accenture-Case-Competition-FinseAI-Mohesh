import type { KPIDefinitionFull } from '../../types'

export default function KPIContractCard({ def }: { def: KPIDefinitionFull }) {
  return (
    <div className="border border-[#1a1a1a] bg-[#0a0a0a] p-4">
      <div className="flex items-start justify-between">
        <div>
          <h4 className="font-black text-white">{def.display_name}</h4>
          <p className="text-xs text-[#555]">{def.kpi_id}</p>
        </div>
        <span className="text-xs text-[#555]">{def.owner_team}</span>
      </div>

      <p className="mt-2 text-sm text-[#888]">{def.description}</p>

      <div className="mt-3">
        <p className="text-xs font-bold uppercase tracking-wide text-[#555]">Formula (SQL)</p>
        <pre className="mt-1 overflow-x-auto border border-[#1a1a1a] bg-black p-2 text-xs text-[#a100ff]">
          {def.formula_sql}
        </pre>
      </div>

      <div className="mt-3 flex flex-wrap gap-4 text-xs text-[#555]">
        <span>Freshness SLA: {def.freshness_sla_minutes} min</span>
        <span>Material threshold: {def.material_threshold_pct}%</span>
      </div>

      {def.drivers.length > 0 && (
        <div className="mt-3">
          <p className="text-xs font-bold uppercase tracking-wide text-[#555]">Driver Dimensions</p>
          <div className="mt-1 flex flex-wrap gap-1">
            {def.drivers.map((d) => (
              <span key={d.dimension} className="bg-[#a100ff]/15 px-2 py-0.5 text-xs text-[#a100ff]">
                {d.dimension} ({d.weight})
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="mt-3">
        <p className="text-xs font-bold uppercase tracking-wide text-[#555]">Access Rules</p>
        <div className="mt-1 space-y-0.5">
          {Object.entries(def.access_roles).map(([role, filter]) => (
            <p key={role} className="text-xs text-[#888]">
              <span className="font-bold text-white">{role}</span>: {filter ?? 'full access'}
            </p>
          ))}
        </div>
      </div>
    </div>
  )
}
