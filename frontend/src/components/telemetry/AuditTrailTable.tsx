import type { AuditEntry } from '../../types'

export default function AuditTrailTable({ entries }: { entries: AuditEntry[] }) {
  if (entries.length === 0) return <p className="text-sm text-[#555]">No audit entries</p>

  return (
    <div className="overflow-x-auto border border-[#1a1a1a]">
      <table className="min-w-full divide-y divide-[#1a1a1a] text-sm">
        <thead className="bg-[#0a0a0a]">
          <tr>
            <th className="px-3 py-2 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Time</th>
            <th className="px-3 py-2 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Event</th>
            <th className="px-3 py-2 text-left text-xs font-bold uppercase tracking-wider text-[#555]">User</th>
            <th className="px-3 py-2 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Resource</th>
            <th className="px-3 py-2 text-right text-xs font-bold uppercase tracking-wider text-[#555]">Latency</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-[#111] bg-black">
          {entries.map((e) => (
            <tr key={e.id} className="hover:bg-[#0a0a0a] transition-colors">
              <td className="px-3 py-2 text-xs text-[#555]">
                {new Date(e.created_at).toLocaleString()}
              </td>
              <td className="px-3 py-2">
                <span className={`px-1.5 py-0.5 text-xs font-bold ${
                  e.event_type.includes('blocked') ? 'bg-red-900/30 text-red-400' :
                  e.event_type.includes('llm') ? 'bg-[#a100ff]/15 text-[#a100ff]' :
                  'bg-[#1a1a1a] text-[#888]'
                }`}>
                  {e.event_type}
                </span>
              </td>
              <td className="px-3 py-2 text-xs text-[#888]">{e.user_id?.slice(0, 8) ?? '—'}</td>
              <td className="px-3 py-2 text-xs text-[#888]">
                {e.resource_type ? `${e.resource_type}/${e.resource_id?.slice(0, 8)}` : '—'}
              </td>
              <td className="px-3 py-2 text-right text-xs text-[#555]">
                {e.latency_ms != null ? `${e.latency_ms}ms` : '—'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
