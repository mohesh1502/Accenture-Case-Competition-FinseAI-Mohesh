import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '../api/client'
import { useInvestigationStore } from '../store/investigationStore'
import type { DataSourceInfo } from '../types'
import FreshnessGauge from '../components/evidence/FreshnessGauge'
import LineageGraph from '../components/evidence/LineageGraph'
import SQLEvidenceViewer from '../components/analyst/SQLEvidenceViewer'
import LoadingSpinner from '../components/shared/LoadingSpinner'

export default function EvidencePage() {
  const { id } = useParams<{ id: string }>()
  const { evidence, fetchEvidence } = useInvestigationStore()
  const [sources, setSources] = useState<DataSourceInfo[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!id) return
    setLoading(true)
    Promise.all([
      fetchEvidence(id),
      api.get('/governance/sources').then((r) => setSources(r.data)).catch(() => {}),
    ]).finally(() => setLoading(false))
  }, [id, fetchEvidence])

  if (loading) return <LoadingSpinner className="mt-20" />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-black text-white">Evidence & Lineage</h2>
        <Link to={`/investigation/${id}`} className="text-sm text-[#a100ff] hover:text-[#8b00db]">
          Back to Investigation
        </Link>
      </div>

      <div className="grid gap-px bg-[#1a1a1a] lg:grid-cols-2">
        <div className="bg-black p-4">
          <h3 className="mb-3 text-sm font-black uppercase tracking-wide text-[#555]">Data Source Freshness</h3>
          <FreshnessGauge sources={sources} />
        </div>
        <div className="bg-black p-4">
          <h3 className="mb-3 text-sm font-black uppercase tracking-wide text-[#555]">Data Lineage</h3>
          <LineageGraph evidence={evidence} />
        </div>
      </div>

      <div>
        <h3 className="mb-3 text-lg font-black text-white">All Evidence</h3>
        <SQLEvidenceViewer evidence={evidence} />
      </div>
    </div>
  )
}
