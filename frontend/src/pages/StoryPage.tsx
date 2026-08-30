import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '../api/client'
import type { NarrativeData, ActionItem } from '../types'
import NarrativeCard from '../components/story/NarrativeCard'
import ActionCard from '../components/story/ActionCard'
import LoadingSpinner from '../components/shared/LoadingSpinner'

export default function StoryPage() {
  const { id } = useParams<{ id: string }>()
  const [narrative, setNarrative] = useState<NarrativeData | null>(null)
  const [actions, setActions] = useState<ActionItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!id) return
    setLoading(true)
    Promise.all([
      api.get(`/insights/${id}/narrative`).then((r) => setNarrative(r.data)).catch(() => {}),
      api.get(`/insights/${id}/actions`).then((r) => setActions(r.data)).catch(() => {}),
    ]).finally(() => setLoading(false))
  }, [id])

  if (loading) return <LoadingSpinner className="mt-20" />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-black text-white">Executive Story</h2>
        <Link
          to={`/investigation/${id}`}
          className="text-sm text-[#a100ff] hover:text-[#8b00db]"
        >
          Back to Investigation
        </Link>
      </div>

      {narrative ? (
        <NarrativeCard data={narrative} />
      ) : (
        <p className="text-sm text-[#555]">No narrative available</p>
      )}

      {actions.length > 0 && (
        <div>
          <h3 className="mb-3 text-lg font-black text-white">Recommended Actions</h3>
          <div className="space-y-3">
            {actions.map((a) => (
              <ActionCard key={a.id} action={a} />
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
