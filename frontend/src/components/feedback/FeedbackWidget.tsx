import { useState } from 'react'
import api from '../../api/client'

interface Props {
  incidentId: string
  onSubmitted: () => void
}

export default function FeedbackWidget({ incidentId, onSubmitted }: Props) {
  const [type, setType] = useState<'accurate' | 'inaccurate' | 'missing_driver' | 'wrong_root_cause'>('accurate')
  const [rating, setRating] = useState(3)
  const [correctedDriver, setCorrectedDriver] = useState('')
  const [correctedCause, setCorrectedCause] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)
    try {
      await api.post('/feedback', {
        incident_id: incidentId,
        feedback_type: type,
        narrative_rating: rating,
        corrected_driver: correctedDriver || null,
        corrected_cause: correctedCause || null,
      })
      onSubmitted()
    } catch {
      // silently fail
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="border border-[#1a1a1a] bg-[#0a0a0a] p-4 space-y-4">
      <h4 className="font-black text-white">Submit Feedback</h4>

      <div>
        <label className="text-xs font-bold uppercase tracking-wide text-[#555]">Feedback Type</label>
        <select
          value={type}
          onChange={(e) => setType(e.target.value as typeof type)}
          className="mt-1 block w-full border border-[#333] bg-[#111] px-3 py-1.5 text-sm text-white focus:border-[#a100ff] focus:outline-none"
        >
          <option value="accurate">Accurate</option>
          <option value="inaccurate">Inaccurate</option>
          <option value="missing_driver">Missing Driver</option>
          <option value="wrong_root_cause">Wrong Root Cause</option>
        </select>
      </div>

      <div>
        <label className="text-xs font-bold uppercase tracking-wide text-[#555]">Narrative Rating (1-5)</label>
        <input
          type="range"
          min={1}
          max={5}
          value={rating}
          onChange={(e) => setRating(Number(e.target.value))}
          className="mt-1 w-full accent-[#a100ff]"
        />
        <span className="text-xs text-[#a100ff]">{rating}/5</span>
      </div>

      {(type === 'missing_driver' || type === 'wrong_root_cause') && (
        <>
          <div>
            <label className="text-xs font-bold uppercase tracking-wide text-[#555]">Corrected Driver</label>
            <input
              type="text"
              value={correctedDriver}
              onChange={(e) => setCorrectedDriver(e.target.value)}
              className="mt-1 block w-full border border-[#333] bg-[#111] px-3 py-1.5 text-sm text-white placeholder-[#555] focus:border-[#a100ff] focus:outline-none"
              placeholder="e.g., seasonal_trend"
            />
          </div>
          <div>
            <label className="text-xs font-bold uppercase tracking-wide text-[#555]">Corrected Cause</label>
            <textarea
              value={correctedCause}
              onChange={(e) => setCorrectedCause(e.target.value)}
              className="mt-1 block w-full border border-[#333] bg-[#111] px-3 py-1.5 text-sm text-white placeholder-[#555] focus:border-[#a100ff] focus:outline-none"
              rows={2}
              placeholder="Describe what the actual cause was..."
            />
          </div>
        </>
      )}

      <button
        type="submit"
        disabled={submitting}
        className="bg-[#a100ff] px-4 py-1.5 text-sm font-bold text-white uppercase tracking-wide hover:bg-[#8b00db] disabled:opacity-50 transition-colors"
      >
        {submitting ? 'Submitting...' : 'Submit Feedback'}
      </button>
    </form>
  )
}
