interface Meta {
  model: string
  input_tokens: number
  output_tokens: number
  cached_tokens?: number
  cost_usd: number
  latency_ms: number
}

export default function LLMSourceBadge({ meta }: { meta: Meta }) {
  return (
    <div className="flex items-center gap-1 border border-[#1a1a1a] bg-[#a100ff]/10 px-2 py-1">
      <span className="text-xs font-bold text-[#a100ff]">LLM</span>
      <span className="text-xs text-[#888]">{meta.model}</span>
      <span className="text-xs text-[#555]">|</span>
      <span className="text-xs text-[#888]">
        {meta.input_tokens + meta.output_tokens} tok
      </span>
      <span className="text-xs text-[#555]">|</span>
      <span className="text-xs text-[#888]">${meta.cost_usd.toFixed(4)}</span>
    </div>
  )
}
