import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useInvestigationStore } from '../store/investigationStore'
import api from '../api/client'
import SHAPWaterfall from '../components/analyst/SHAPWaterfall'
import SQLEvidenceViewer from '../components/analyst/SQLEvidenceViewer'
import TrendChart from '../components/analyst/TrendChart'
import LoadingSpinner from '../components/shared/LoadingSpinner'

export default function AnalystPage() {
  const { id } = useParams<{ id: string }>()
  const { drivers, evidence, shapData, fetchDrivers, fetchEvidence, fetchShap } = useInvestigationStore()
  const [history, setHistory] = useState<Array<{ snapshot_time: string; value: number }>>([])
  const [incident, setIncident] = useState<Record<string, unknown> | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!id) return
    setLoading(true)
    Promise.all([
      fetchDrivers(id),
      fetchEvidence(id),
      fetchShap(id),
      api.get(`/kpis/incidents/${id}`).then((r) => {
        setIncident(r.data)
        return api.get(`/kpis/${r.data.kpi_id}/history`).then((h) => setHistory(h.data))
      }).catch(() => {}),
    ]).finally(() => setLoading(false))
  }, [id, fetchDrivers, fetchEvidence, fetchShap])

  if (loading) return <LoadingSpinner className="mt-20" />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-black text-white">Analyst Deep-Dive</h2>
        <Link to={`/investigation/${id}`} className="text-sm text-[#a100ff] hover:text-[#8b00db]">
          Back to Investigation
        </Link>
      </div>

      {history.length > 0 && (
        <TrendChart data={history} label={(incident?.kpi_id as string) ?? 'KPI'} />
      )}

      {shapData && <SHAPWaterfall data={shapData} />}

      <div>
        <h3 className="mb-3 text-lg font-black text-white">SQL Evidence & Lineage</h3>
        <SQLEvidenceViewer evidence={evidence} />
      </div>
    </div>
  )
}
