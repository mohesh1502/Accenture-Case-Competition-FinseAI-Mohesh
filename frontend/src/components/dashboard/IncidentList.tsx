import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import type { IncidentSummary } from '../../types'
import api from '../../api/client'

const SEV_COLOR: Record<string, string> = {
  critical: 'text-red-400 bg-red-900/30',
  high: 'text-orange-400 bg-orange-900/30',
  medium: 'text-amber-400 bg-amber-900/30',
  low: 'text-[#888] bg-[#1a1a1a]',
}

const DOT_COLOR: Record<string, string> = {
  critical: 'bg-red-500',
  high: 'bg-orange-500',
  medium: 'bg-amber-500',
  low: 'bg-[#555]',
}

interface DriverPreview {
  driver_dimension: string
  driver_value: string
  contribution_pct: number
  analysis_method: string
  method_count: number
}

interface IncidentDetail {
  drivers: DriverPreview[]
  confidence?: { score: number }
}

export default function IncidentList({ incidents }: { incidents: IncidentSummary[] }) {
  const navigate = useNavigate()
  const [expanded, setExpanded] = useState<string | null>(null)
  const [details, setDetails] = useState<Record<string, IncidentDetail>>({})
  const [loadingId, setLoadingId] = useState<string | null>(null)

  if (incidents.length === 0) {
    return (
      <div className="border border-[#1a1a1a] bg-[#0a0a0a] p-10 text-center">
        <p className="text-sm text-[#555]">No active incidents</p>
        <p className="text-xs text-[#444]">All KPIs are within normal range</p>
      </div>
    )
  }

  const toggleExpand = async (id: string) => {
    if (expanded === id) { setExpanded(null); return }
    setExpanded(id)
    if (!details[id]) {
      setLoadingId(id)
      try {
        const [driverRes, confRes] = await Promise.all([
          api.get(`/investigation/${id}/drivers`),
          api.get(`/investigation/${id}/confidence`).catch(() => ({ data: null })),
        ])
        setDetails((prev) => ({
          ...prev,
          [id]: { drivers: driverRes.data.slice(0, 5), confidence: confRes.data },
        }))
      } catch {
        setDetails((prev) => ({ ...prev, [id]: { drivers: [] } }))
      } finally {
        setLoadingId(null)
      }
    }
  }

  return (
    <div className="divide-y divide-[#1a1a1a] border border-[#1a1a1a]">
      {incidents.map((inc) => {
        const isExpanded = expanded === inc.id
        const detail = details[inc.id]

        return (
          <div key={inc.id} className="bg-[#0a0a0a]">
            {/* Row */}
            <button
              onClick={() => toggleExpand(inc.id)}
              className="flex w-full items-center justify-between px-5 py-4 text-left transition-colors hover:bg-[#111]"
            >
              <div className="flex items-center gap-3">
                <div className={`h-2 w-2 ${DOT_COLOR[inc.severity] || DOT_COLOR.low} ${inc.severity === 'critical' ? 'animate-pulse' : ''}`} />
                <span className="text-sm font-bold text-white">{inc.kpi_id}</span>
                <span className="text-xs text-[#555]">
                  {new Date(inc.detected_at).toLocaleDateString()} {new Date(inc.detected_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
              <div className="flex items-center gap-3">
                <span className={`text-sm font-bold ${inc.movement_direction === 'down' ? 'text-red-400' : 'text-emerald-400'}`}>
                  {inc.movement_direction === 'down' ? '' : '+'}{inc.pct_change.toFixed(1)}%
                </span>
                <span className={`px-2 py-0.5 text-xs font-bold ${SEV_COLOR[inc.severity] || SEV_COLOR.low}`}>
                  {inc.severity}
                </span>
                <svg className={`h-4 w-4 text-[#555] transition-transform ${isExpanded ? 'rotate-180' : ''}`} fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
                </svg>
              </div>
            </button>

            {/* Expanded */}
            {isExpanded && (
              <div className="border-t border-[#1a1a1a] bg-black px-5 py-5">
                {loadingId === inc.id ? (
                  <div className="flex items-center gap-2 py-4 justify-center">
                    <div className="h-4 w-4 animate-spin border-2 border-[#333] border-t-[#a100ff]" />
                    <span className="text-sm text-[#555]">Loading analysis...</span>
                  </div>
                ) : detail && detail.drivers.length > 0 ? (
                  <div className="space-y-5">
                    {/* Impact */}
                    <div className="flex items-center gap-4 border border-[#1a1a1a] bg-[#0a0a0a] p-4">
                      <div className={`flex h-10 w-10 items-center justify-center ${inc.movement_direction === 'down' ? 'bg-red-900/30' : 'bg-emerald-900/30'}`}>
                        <svg className={`h-5 w-5 ${inc.movement_direction === 'down' ? 'text-red-400' : 'text-emerald-400'}`} fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" d={inc.movement_direction === 'down' ? 'M19.5 13.5L12 21m0 0l-7.5-7.5M12 21V3' : 'M4.5 10.5L12 3m0 0l7.5 7.5M12 3v18'} />
                        </svg>
                      </div>
                      <div>
                        <p className="text-sm font-bold text-white">
                          {inc.kpi_id} {inc.movement_direction === 'down' ? 'decreased' : 'increased'} by {Math.abs(inc.pct_change).toFixed(1)}%
                        </p>
                        <p className="text-xs text-[#666]">
                          Impact: ${Math.abs(inc.abs_impact).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                          {detail.confidence && (
                            <span className="ml-3">
                              Confidence: <span className={`font-bold ${detail.confidence.score >= 0.75 ? 'text-emerald-400' : detail.confidence.score >= 0.5 ? 'text-amber-400' : 'text-red-400'}`}>
                                {(detail.confidence.score * 100).toFixed(0)}%
                              </span>
                            </span>
                          )}
                        </p>
                      </div>
                    </div>

                    {/* Drivers */}
                    <div>
                      <p className="mb-3 text-xs font-bold uppercase tracking-widest text-[#a100ff]">Root Cause Drivers</p>
                      <div className="divide-y divide-[#1a1a1a] border border-[#1a1a1a]">
                        {detail.drivers.map((d, i) => {
                          const barWidth = Math.min(Math.abs(d.contribution_pct) * 3, 100)
                          return (
                            <div key={i} className="bg-[#0a0a0a] px-4 py-3">
                              <div className="flex items-center justify-between">
                                <div className="flex items-center gap-3">
                                  <span className="flex h-5 w-5 items-center justify-center bg-white text-xs font-black text-black">{i + 1}</span>
                                  <span className="text-sm font-bold text-white">{d.driver_dimension}</span>
                                  <span className="text-sm text-[#888]">{d.driver_value}</span>
                                </div>
                                <div className="flex items-center gap-3">
                                  <span className={`text-sm font-black ${d.contribution_pct < 0 ? 'text-red-400' : 'text-emerald-400'}`}>
                                    {d.contribution_pct > 0 ? '+' : ''}{d.contribution_pct.toFixed(1)}%
                                  </span>
                                  <span className="bg-[#a100ff]/15 px-2 py-0.5 text-xs font-bold text-[#a100ff]">
                                    {d.method_count} methods
                                  </span>
                                </div>
                              </div>
                              <div className="mt-2 h-1 w-full bg-[#1a1a1a]">
                                <div
                                  className={`h-full ${d.contribution_pct < 0 ? 'bg-red-500' : 'bg-emerald-500'}`}
                                  style={{ width: `${barWidth}%` }}
                                />
                              </div>
                            </div>
                          )
                        })}
                      </div>
                    </div>

                    {/* CTA */}
                    <button
                      onClick={() => navigate(`/investigation/${inc.id}`)}
                      className="w-full bg-[#a100ff] py-3 text-sm font-bold text-white uppercase tracking-wide hover:bg-[#8b00db] transition-colors"
                    >
                      Full Investigation &gt;
                    </button>
                  </div>
                ) : detail ? (
                  <div className="py-6 text-center">
                    <p className="text-sm text-[#555]">No driver analysis available yet.</p>
                    <button
                      onClick={() => navigate(`/investigation/${inc.id}`)}
                      className="mt-2 text-sm font-bold text-[#a100ff] hover:underline"
                    >
                      Run pipeline to generate analysis
                    </button>
                  </div>
                ) : null}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
