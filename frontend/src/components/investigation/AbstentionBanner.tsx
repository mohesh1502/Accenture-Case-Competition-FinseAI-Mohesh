interface Props {
  reason: string
  score: number
}

export default function AbstentionBanner({ reason, score }: Props) {
  return (
    <div className="border border-red-900 bg-red-950/30 p-4">
      <div className="flex items-start gap-3">
        <span className="mt-0.5 text-red-400 font-black text-lg">!</span>
        <div>
          <h4 className="font-black text-red-400">Analysis Withheld</h4>
          <p className="mt-1 text-sm text-red-400/80">
            Confidence score ({(score * 100).toFixed(0)}%) is below the 50% threshold.
            The system cannot provide a reliable root cause analysis.
          </p>
          <p className="mt-2 text-sm text-[#888]">{reason}</p>
        </div>
      </div>
    </div>
  )
}
