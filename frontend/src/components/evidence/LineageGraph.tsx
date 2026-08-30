import type { EvidenceRow } from '../../types'

export default function LineageGraph({ evidence }: { evidence: EvidenceRow[] }) {
  const lineage = evidence.filter((e) => e.evidence_type === 'lineage')

  if (lineage.length === 0) {
    return <p className="text-sm text-[#555]">No lineage data available</p>
  }

  return (
    <div className="space-y-3">
      {lineage.map((e) => {
        const content = e.content_json as Record<string, unknown>
        const upstream = (content.upstream ?? []) as Array<{ table: string; transform: string }>
        return (
          <div key={e.id} className="border border-[#1a1a1a] bg-[#0a0a0a] p-4">
            <h4 className="text-sm font-bold text-white">{e.title}</h4>
            <div className="mt-3 flex flex-wrap items-center gap-2">
              {upstream.map((u, i) => (
                <div key={i} className="flex items-center gap-1">
                  <span className="bg-[#a100ff]/15 px-2 py-1 text-xs text-[#a100ff]">{u.table}</span>
                  <span className="text-xs text-[#555]">&rarr;</span>
                  <span className="text-xs text-[#888]">{u.transform}</span>
                  {i < upstream.length - 1 && <span className="text-xs text-[#555]">&rarr;</span>}
                </div>
              ))}
            </div>
          </div>
        )
      })}
    </div>
  )
}
