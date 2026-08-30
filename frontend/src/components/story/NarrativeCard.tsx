import type { NarrativeData } from '../../types'
import LLMSourceBadge from './LLMSourceBadge'

export default function NarrativeCard({ data }: { data: NarrativeData }) {
  if (data.abstained) {
    return (
      <div className="border border-red-900/50 bg-red-900/10 p-6">
        <h3 className="text-lg font-black text-red-400">Narrative Withheld</h3>
        <p className="mt-2 text-sm text-red-300/80">
          {data.abstention_reason ?? 'Confidence below threshold — no reliable narrative can be generated.'}
        </p>
        <p className="mt-1 text-xs text-red-400/60">
          Confidence: {(data.confidence_score * 100).toFixed(0)}%
        </p>
      </div>
    )
  }

  const n = data.narrative!

  return (
    <div className="border border-[#1a1a1a] bg-[#0a0a0a] p-6">
      <div className="flex items-start justify-between">
        <h3 className="text-lg font-black text-white">{n.headline}</h3>
        {data.llm_meta && <LLMSourceBadge meta={data.llm_meta} />}
      </div>

      <div className="mt-4 space-y-3">
        {n.explanation_paragraphs.map((p, i) => (
          <p key={i} className="text-sm leading-relaxed text-[#888]">{p}</p>
        ))}
      </div>

      {n.key_drivers.length > 0 && (
        <div className="mt-4 border-l-2 border-[#a100ff] bg-[#a100ff]/5 pl-4 py-3">
          <h4 className="mb-2 text-xs font-black uppercase tracking-widest text-[#a100ff]">Key Drivers</h4>
          {n.key_drivers.map((d, i) => (
            <p key={i} className="text-sm text-[#ccc]">
              <span className="text-[#a100ff] mr-2">&gt;</span>{d}
            </p>
          ))}
        </div>
      )}

      {n.confidence_note && (
        <div className="mt-4 border border-[#1a1a1a] bg-black px-4 py-3">
          <p className="text-xs italic text-[#666]">{n.confidence_note}</p>
        </div>
      )}

      <p className="mt-3 text-xs text-[#555]">Data as of: {n.data_as_of}</p>
    </div>
  )
}
