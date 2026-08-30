import type { LLMCallEntry } from '../../types'

export default function LLMCallLog({ calls }: { calls: LLMCallEntry[] }) {
  if (calls.length === 0) return <p className="text-sm text-[#555]">No LLM calls recorded</p>

  return (
    <div className="overflow-x-auto border border-[#1a1a1a]">
      <table className="min-w-full divide-y divide-[#1a1a1a] text-sm">
        <thead className="bg-[#0a0a0a]">
          <tr>
            <th className="px-3 py-2 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Time</th>
            <th className="px-3 py-2 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Model</th>
            <th className="px-3 py-2 text-left text-xs font-bold uppercase tracking-wider text-[#555]">Purpose</th>
            <th className="px-3 py-2 text-right text-xs font-bold uppercase tracking-wider text-[#555]">In Tok</th>
            <th className="px-3 py-2 text-right text-xs font-bold uppercase tracking-wider text-[#555]">Out Tok</th>
            <th className="px-3 py-2 text-right text-xs font-bold uppercase tracking-wider text-[#555]">Cached</th>
            <th className="px-3 py-2 text-right text-xs font-bold uppercase tracking-wider text-[#555]">Cost</th>
            <th className="px-3 py-2 text-right text-xs font-bold uppercase tracking-wider text-[#555]">Latency</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-[#111] bg-black">
          {calls.map((c) => (
            <tr key={c.id} className="hover:bg-[#0a0a0a] transition-colors">
              <td className="px-3 py-2 text-xs text-[#555]">
                {new Date(c.created_at).toLocaleString()}
              </td>
              <td className="px-3 py-2 text-xs text-[#888]">{c.llm_model}</td>
              <td className="px-3 py-2 text-xs text-[#888]">{c.llm_purpose}</td>
              <td className="px-3 py-2 text-right text-xs text-[#888]">{c.input_tokens.toLocaleString()}</td>
              <td className="px-3 py-2 text-right text-xs text-[#888]">{c.output_tokens.toLocaleString()}</td>
              <td className="px-3 py-2 text-right text-xs text-[#888]">{c.cached_tokens.toLocaleString()}</td>
              <td className="px-3 py-2 text-right text-xs text-[#888]">${c.cost_usd?.toFixed(4) ?? '—'}</td>
              <td className="px-3 py-2 text-right text-xs text-[#888]">{c.latency_ms}ms</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
