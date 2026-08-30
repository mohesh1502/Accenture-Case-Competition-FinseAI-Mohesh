import type { TelemetrySummary } from '../../types'

export default function CostEstimateCard({ summary }: { summary: TelemetrySummary | null }) {
  if (!summary) return null

  return (
    <div className="border border-[#1a1a1a] bg-[#0a0a0a] p-4">
      <h4 className="text-sm font-black uppercase tracking-wide text-[#555]">Cost & Usage</h4>
      <div className="mt-3 grid grid-cols-2 gap-px bg-[#1a1a1a]">
        <div className="bg-[#0a0a0a] p-3">
          <p className="text-xs text-[#555]">Total LLM Cost</p>
          <p className="text-lg font-black text-white">${summary.total_llm_cost_usd.toFixed(4)}</p>
        </div>
        <div className="bg-[#0a0a0a] p-3">
          <p className="text-xs text-[#555]">LLM Calls</p>
          <p className="text-lg font-black text-white">{summary.llm_calls}</p>
        </div>
        <div className="bg-[#0a0a0a] p-3">
          <p className="text-xs text-[#555]">Avg Latency</p>
          <p className="text-lg font-black text-white">{summary.avg_latency_ms.toFixed(0)}ms</p>
        </div>
        <div className="bg-[#0a0a0a] p-3">
          <p className="text-xs text-[#555]">Total Requests</p>
          <p className="text-lg font-black text-white">{summary.total_requests}</p>
        </div>
        <div className="bg-[#0a0a0a] p-3">
          <p className="text-xs text-[#555]">Input Tokens</p>
          <p className="text-sm font-bold text-[#888]">{summary.total_input_tokens.toLocaleString()}</p>
        </div>
        <div className="bg-[#0a0a0a] p-3">
          <p className="text-xs text-[#555]">Cached Tokens</p>
          <p className="text-sm font-bold text-[#888]">{summary.total_cached_tokens.toLocaleString()}</p>
        </div>
      </div>
    </div>
  )
}
