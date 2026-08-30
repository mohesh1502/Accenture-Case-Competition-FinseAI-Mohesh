import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useInvestigationStore } from '../store/investigationStore'
import api from '../api/client'
import DriverRankTable from '../components/investigation/DriverRankTable'
import WaterfallChart from '../components/investigation/WaterfallChart'
import SegmentHeatmap from '../components/investigation/SegmentHeatmap'
import ConfidenceMeter from '../components/investigation/ConfidenceMeter'
import AbstentionBanner from '../components/investigation/AbstentionBanner'
import LoadingSpinner from '../components/shared/LoadingSpinner'

export default function InvestigationPage() {
  const { id } = useParams<{ id: string }>()
  const { drivers, evidence, loading, fetchDrivers, fetchEvidence } = useInvestigationStore()
  const [incident, setIncident] = useState<Record<string, unknown> | null>(null)
  const [confidence, setConfidence] = useState<{
    score: number
    components: Array<{ name: string; score: number; weight: number }>
    issues: string[]
  } | null>(null)

  useEffect(() => {
    if (!id) return
    fetchDrivers(id)
    fetchEvidence(id)
    api.get(`/kpis/incidents/${id}`).then((r) => setIncident(r.data)).catch(() => {})
    api.get(`/investigation/${id}/confidence`).then((r) => setConfidence(r.data)).catch(() => {})
  }, [id, fetchDrivers, fetchEvidence])

  if (loading) return <LoadingSpinner className="mt-20" />

  const confScore = confidence?.score ?? (incident?.confidence_score as number | undefined) ?? 0.75
  const isAbstaining = confScore < 0.50

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-black text-white">KPI Investigation</h2>
          {incident && (
            <p className="mt-1 text-sm text-[#888]">
              <span className="font-bold text-white">{incident.kpi_id as string}</span>
              {' \u2014 '}{incident.movement_direction as string}{' '}
              <span className={`font-black ${(incident.movement_direction as string) === 'down' ? 'text-red-400' : 'text-emerald-400'}`}>
                {(incident.pct_change as number)?.toFixed(1)}%
              </span>
            </p>
          )}
        </div>
        <div className="flex gap-px bg-[#1a1a1a]">
          <Link to={`/story/${id}`} className="bg-[#a100ff] px-4 py-2 text-sm font-bold text-white hover:bg-[#8b00db] transition-colors">
            View Story
          </Link>
          <Link to={`/analyst/${id}`} className="bg-[#0a0a0a] px-4 py-2 text-sm font-medium text-[#888] hover:text-white transition-colors">
            Analyst View
          </Link>
          <Link to={`/evidence/${id}`} className="bg-[#0a0a0a] px-4 py-2 text-sm font-medium text-[#888] hover:text-white transition-colors">
            Evidence
          </Link>
        </div>
      </div>

      {isAbstaining && (
        <AbstentionBanner
          reason={confidence?.issues?.join('; ') ?? 'Confidence below threshold'}
          score={confScore}
        />
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <DriverRankTable drivers={drivers} />
          <WaterfallChart drivers={drivers} />
        </div>
        <div className="space-y-6">
          <ConfidenceMeter score={confScore} components={confidence?.components} />
          <SegmentHeatmap drivers={drivers} />
        </div>
      </div>
    </div>
  )
}
