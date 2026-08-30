function getLevel(score: number): { color: string; label: string } {
  if (score >= 0.75) return { color: 'bg-emerald-900/40 text-emerald-400', label: 'High' }
  if (score >= 0.50) return { color: 'bg-amber-900/40 text-amber-400', label: 'Medium' }
  return { color: 'bg-red-900/40 text-red-400', label: 'Low' }
}

export default function ConfidenceBadge({ score }: { score: number | null }) {
  if (score == null) return <span className="text-xs text-[#555]">N/A</span>
  const { color, label } = getLevel(score)
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 text-xs font-medium ${color}`}>
      {label} ({(score * 100).toFixed(0)}%)
    </span>
  )
}
