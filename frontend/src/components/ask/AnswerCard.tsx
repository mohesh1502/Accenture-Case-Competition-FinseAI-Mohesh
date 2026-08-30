interface LLMMeta {
  intent_model?: string
  response_model?: string
  intent_tokens?: number
  response_tokens?: number
  total_cost_usd?: number
  model?: string
  total_tokens?: number
  cost_usd?: number
}

interface ParsedAnswer {
  headline?: string
  explanation_paragraphs?: string[]
  key_drivers?: Array<{ driver: string; impact: string }> | string[]
  confidence_note?: string
  data_as_of?: string
}

interface Answer {
  answer: string
  intent: string | Record<string, unknown>
  routing?: string
  routing_explanation?: string
  evidence_ids?: string[]
  llm_meta?: LLMMeta
}

function parseAnswer(raw: string): ParsedAnswer | null {
  // Try ```json ... ``` wrapped
  const m = raw.match(/```(?:json)?\s*([\s\S]*?)```/)
  if (m) { try { return JSON.parse(m[1]) } catch { /* */ } }
  // Try raw JSON
  try { return JSON.parse(raw) } catch { /* */ }
  // Try extracting first { ... } block
  const braceMatch = raw.match(/\{[\s\S]*\}/)
  if (braceMatch) { try { return JSON.parse(braceMatch[0]) } catch { /* */ } }
  return null
}

export default function AnswerCard({ data }: { data: Answer }) {
  const intentLabel =
    typeof data.intent === 'string'
      ? data.intent
      : (data.intent as Record<string, unknown>)?.intent ?? 'unknown'

  const model = data.llm_meta?.response_model || data.llm_meta?.model || ''
  const tokens =
    (data.llm_meta?.intent_tokens ?? 0) + (data.llm_meta?.response_tokens ?? 0) ||
    data.llm_meta?.total_tokens || 0
  const cost = data.llm_meta?.total_cost_usd ?? data.llm_meta?.cost_usd ?? 0
  const parsed = parseAnswer(data.answer)

  return (
    <div className="border border-[#1a1a1a] bg-[#0a0a0a]">
      {/* Header */}
      <div className="flex items-center gap-3 border-b border-[#1a1a1a] px-5 py-3">
        <svg className="h-4 w-4 text-[#a100ff]" viewBox="0 0 24 24" fill="currentColor">
          <path d="M13.025 1L2 13h7.5L8 23l12.975-13H13.5L15 1z" />
        </svg>
        <span className="text-sm font-bold text-white">FINSE AI</span>
        <span className="bg-[#1a1a1a] px-2 py-0.5 text-xs font-medium text-[#888]">{String(intentLabel)}</span>
      </div>

      {/* Body */}
      <div className="px-5 py-4">
        {parsed ? (
          <div className="space-y-3">
            {parsed.headline && <h3 className="text-base font-black text-white">{parsed.headline}</h3>}
            {parsed.explanation_paragraphs?.map((p, i) => (
              <p key={i} className="text-sm leading-relaxed text-[#888]">{p}</p>
            ))}
            {parsed.key_drivers && parsed.key_drivers.length > 0 && (
              <div className="border-l-2 border-[#a100ff] bg-[#a100ff]/5 pl-4 py-3">
                <p className="mb-2 text-xs font-black uppercase tracking-widest text-[#a100ff]">Key Drivers</p>
                {parsed.key_drivers.map((d, i) => (
                  <p key={i} className="text-sm text-[#ccc]">
                    <span className="text-[#a100ff] mr-2">&gt;</span>
                    {typeof d === 'string' ? d : `${d.driver}: ${d.impact}`}
                  </p>
                ))}
              </div>
            )}
            {parsed.confidence_note && (
              <div className="border border-[#1a1a1a] bg-black px-4 py-3">
                <p className="text-xs text-[#666]">{parsed.confidence_note}</p>
              </div>
            )}
          </div>
        ) : (
          <p className="text-sm leading-relaxed text-[#888] whitespace-pre-wrap">{data.answer}</p>
        )}
      </div>

      {/* Footer */}
      {data.llm_meta && (
        <div className="flex items-center justify-end gap-2 border-t border-[#1a1a1a] px-5 py-2">
          <span className="bg-[#a100ff]/15 px-2 py-0.5 text-xs font-bold text-[#a100ff]">LLM</span>
          <span className="font-mono text-xs text-[#555]">{model} | {tokens.toLocaleString()} tok | ${cost.toFixed(4)}</span>
        </div>
      )}
    </div>
  )
}
