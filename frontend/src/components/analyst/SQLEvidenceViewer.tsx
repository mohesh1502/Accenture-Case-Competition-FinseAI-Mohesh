import type { EvidenceRow } from '../../types'
import MethodBadge from '../shared/MethodBadge'

export default function SQLEvidenceViewer({ evidence }: { evidence: EvidenceRow[] }) {
  if (evidence.length === 0) return <p className="text-sm text-[#555]">No evidence available</p>

  return (
    <div className="space-y-3">
      {evidence.map((e) => (
        <div key={e.id} className="border border-[#1a1a1a] bg-[#0a0a0a] p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-sm font-bold text-white">{e.title}</span>
              <MethodBadge method={e.method_label} />
            </div>
            <span className="text-xs text-[#555]">{e.evidence_type}</span>
          </div>

          {e.content_json && (
            <pre className="mt-2 overflow-x-auto border border-[#1a1a1a] bg-black p-3 text-xs text-[#888]">
              {typeof e.content_json === 'string'
                ? e.content_json
                : JSON.stringify(e.content_json, null, 2)}
            </pre>
          )}

          {e.source_tables.length > 0 && (
            <div className="mt-2 flex flex-wrap gap-1">
              {e.source_tables.map((t) => (
                <span key={t} className="bg-[#a100ff]/15 px-1.5 py-0.5 text-xs text-[#a100ff]">
                  {t}
                </span>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
