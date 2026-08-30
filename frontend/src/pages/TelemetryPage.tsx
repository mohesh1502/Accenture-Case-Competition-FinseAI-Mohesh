import { useEffect } from 'react'
import { useTelemetryStore } from '../store/telemetryStore'
import LatencyChart from '../components/telemetry/LatencyChart'
import CostEstimateCard from '../components/telemetry/CostEstimateCard'
import LLMCallLog from '../components/telemetry/LLMCallLog'
import AuditTrailTable from '../components/telemetry/AuditTrailTable'
import LoadingSpinner from '../components/shared/LoadingSpinner'

export default function TelemetryPage() {
  const { summary, llmCalls, auditLog, loading, fetchSummary, fetchLLMCalls, fetchAudit } = useTelemetryStore()

  useEffect(() => {
    fetchSummary()
    fetchLLMCalls()
    fetchAudit()
  }, [fetchSummary, fetchLLMCalls, fetchAudit])

  if (loading && !summary) return <LoadingSpinner className="mt-20" />

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-black text-white">Telemetry & Audit</h2>

      <div className="grid gap-px bg-[#1a1a1a] lg:grid-cols-2">
        <CostEstimateCard summary={summary} />
        <LatencyChart calls={llmCalls} />
      </div>

      <div>
        <h3 className="mb-3 text-lg font-black text-white">LLM Call Log</h3>
        <LLMCallLog calls={llmCalls} />
      </div>

      <div>
        <h3 className="mb-3 text-lg font-black text-white">Audit Trail</h3>
        <AuditTrailTable entries={auditLog} />
      </div>
    </div>
  )
}
