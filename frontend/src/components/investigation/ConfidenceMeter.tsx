interface Props {
  score: number
  components?: Array<{ name: string; score: number; weight: number }>
}

function meterColor(score: number) {
  if (score >= 0.75) return 'bg-emerald-500'
  if (score >= 0.50) return 'bg-amber-500'
  return 'bg-red-500'
}

export default function ConfidenceMeter({ score, components }: Props) {
  const pct = Math.round(score * 100)

  return (
    <div className="border border-[#1a1a1a]">
      <div className="flex items-center justify-between border-b border-[#1a1a1a] bg-[#0a0a0a] px-5 py-3">
        <span className="text-sm font-black text-white">Confidence</span>
        <span className="text-xl font-black text-white">{pct}%</span>
      </div>
      <div className="bg-black p-4">
        <div className="mb-4 h-2 bg-[#1a1a1a]">
          <div className={`h-full transition-all ${meterColor(score)}`} style={{ width: `${pct}%` }} />
        </div>

        {score < 0.50 && (
          <div className="mb-4 border border-red-900 bg-red-950/30 p-3 text-xs font-medium text-red-400">
            Below threshold (50%) &mdash; root cause analysis withheld
          </div>
        )}

        {components && components.length > 0 && (
          <div className="space-y-2">
            {components.map((c) => (
              <div key={c.name} className="flex items-center gap-2 text-xs">
                <span className="w-28 text-[#888]">{c.name}</span>
                <div className="h-1.5 flex-1 bg-[#1a1a1a]">
                  <div className={`h-full ${meterColor(c.score)}`} style={{ width: `${Math.round(c.score * 100)}%` }} />
                </div>
                <span className="w-8 text-right font-bold text-white">{Math.round(c.score * 100)}%</span>
                <span className="w-6 text-[#555]">&times;{c.weight}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
