import { useEffect } from 'react'
import { useKPIStore } from '../store/kpiStore'
import { useScenarioStore } from '../store/scenarioStore'
import KPICardGrid from '../components/dashboard/KPICardGrid'
import IncidentList from '../components/dashboard/IncidentList'
import LoadingSpinner from '../components/shared/LoadingSpinner'

const SCENARIO_CONTEXT: Record<string, { title: string; description: string; color: string }> = {
  scenario_01: {
    title: 'Multi-Factor Revenue Drop',
    description:
      'Revenue has fallen approximately 18% over the last 3 days due to four simultaneous factors. Mobile conversion rates dropped 38% suggesting a checkout or UX issue on mobile devices. 23 top-selling SKUs went out of stock causing lost sales. Paid search marketing spend was cut by 40% reducing inbound traffic. The product mix shifted away from high-margin categories (watches, fashion, health & beauty dropped from 35% to 18% of sales), compressing overall margins. The drivers below are ranked by their contribution to the total revenue decline.',
    color: '#a100ff',
  },
  scenario_02: {
    title: 'Low Confidence — Analysis Withheld',
    description:
      'The system has detected a conversion rate anomaly but is refusing to attribute a root cause because the underlying data is unreliable. The orders data source is 6 hours stale against a 30-minute SLA. Web analytics shows conflicting conversion figures (orders imply 3.1% while sessions imply 6.2%). The inventory data has a 34% null rate making it unusable for analysis. Because the five analytical methods cannot agree on a cause and the confidence score (0.38) is below the 0.50 threshold, the engine has withheld its narrative rather than producing a potentially misleading explanation.',
    color: '#ef4444',
  },
  scenario_03: {
    title: 'Sparse History — New Product Launch',
    description:
      'A new product (WaveSound Pro Headphones) was launched 8 days ago in the Electronics > Audio category. With only 8 days of order data there is insufficient history for reliable trend analysis, regression, or SHAP explainability. The system has flagged this with a low confidence score (0.52) and is using peer category benchmarks instead of historical comparisons. No prior period exists for percentage change calculations. The incident is marked as low severity because the system acknowledges it cannot draw meaningful conclusions from such a small sample.',
    color: '#f59e0b',
  },
  scenario_04: {
    title: 'Role-Based Security Demo',
    description:
      'A severe revenue anomaly (-87.5%) has been injected exclusively in the East region while the West region shows normal baseline performance. If you are logged in as the East Regional Manager (James Okonkwo), you will see this anomaly prominently. If you are the West Regional Manager (Priya Kapoor), you should see normal KPIs for your region. Any attempt by a Regional Manager to access data outside their assigned region is blocked by the system and logged in the audit trail on the Telemetry page.',
    color: '#3b82f6',
  },
}

export default function DashboardPage() {
  const { kpis, incidents, loading, fetchKPIs, fetchIncidents } = useKPIStore()
  const activeScenario = useScenarioStore((s) => s.activeScenario)

  useEffect(() => {
    fetchKPIs()
    fetchIncidents()
  }, [fetchKPIs, fetchIncidents])

  if (loading && kpis.length === 0) return <LoadingSpinner className="mt-20" />

  const scenarioInfo = activeScenario ? SCENARIO_CONTEXT[activeScenario] : null

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-black text-white">Executive Dashboard</h2>
        <p className="mt-1 text-sm text-[#666]">Real-time KPI monitoring and anomaly detection</p>
      </div>

      {scenarioInfo && (
        <div className="border-l-4 bg-[#0a0a0a] p-5" style={{ borderColor: scenarioInfo.color }}>
          <div className="flex items-center gap-3 mb-3">
            <span className="h-2 w-2 animate-pulse" style={{ background: scenarioInfo.color }} />
            <h3 className="text-sm font-black uppercase tracking-widest" style={{ color: scenarioInfo.color }}>
              Active Scenario: {scenarioInfo.title}
            </h3>
          </div>
          <p className="text-sm leading-relaxed text-[#888]">{scenarioInfo.description}</p>
        </div>
      )}

      <KPICardGrid kpis={kpis} incidents={incidents} />
      <div>
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h3 className="text-lg font-black text-white">Active Incidents</h3>
            <p className="text-xs text-[#555]">Click an incident to see root cause analysis</p>
          </div>
          {incidents.length > 0 && (
            <span className="flex items-center gap-2 bg-red-900/30 px-3 py-1 text-xs font-bold text-red-400">
              <span className="h-2 w-2 animate-pulse bg-red-500" />
              {incidents.length} active
            </span>
          )}
        </div>
        <IncidentList incidents={incidents} />
      </div>
    </div>
  )
}
