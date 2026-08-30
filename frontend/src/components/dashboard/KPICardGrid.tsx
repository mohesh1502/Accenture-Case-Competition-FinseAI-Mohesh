import type { KPISummary } from '../../types'
import KPICard from './KPICard'
import { useNavigate } from 'react-router-dom'

interface Props {
  kpis: KPISummary[]
  incidents: Array<{ id: string; kpi_id: string }>
}

export default function KPICardGrid({ kpis, incidents }: Props) {
  const navigate = useNavigate()

  const handleClick = (kpiId: string) => {
    const incident = incidents.find((i) => i.kpi_id === kpiId)
    if (incident) navigate(`/investigation/${incident.id}`)
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
      {kpis.map((kpi) => (
        <KPICard key={kpi.kpi_id} kpi={kpi} onClick={() => handleClick(kpi.kpi_id)} />
      ))}
    </div>
  )
}
