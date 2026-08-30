import { useEffect, useState } from 'react'
import api from '../api/client'
import type { KPIDefinitionFull, DataSourceInfo } from '../types'
import KPIContractCard from '../components/governance/KPIContractCard'
import FreshnessGauge from '../components/evidence/FreshnessGauge'
import LoadingSpinner from '../components/shared/LoadingSpinner'

export default function GovernancePage() {
  const [definitions, setDefinitions] = useState<KPIDefinitionFull[]>([])
  const [sources, setSources] = useState<DataSourceInfo[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    Promise.all([
      api.get('/governance/definitions').then((r) => setDefinitions(r.data)),
      api.get('/governance/sources').then((r) => setSources(r.data)),
    ]).catch(() => {}).finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner className="mt-20" />

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-black text-white">KPI Governance</h2>

      <div className="grid gap-px bg-[#1a1a1a] lg:grid-cols-2">
        {definitions.map((d) => (
          <KPIContractCard key={d.kpi_id} def={d} />
        ))}
      </div>

      <div>
        <h3 className="mb-3 text-lg font-black text-white">Data Source Status</h3>
        <FreshnessGauge sources={sources} />
      </div>
    </div>
  )
}
