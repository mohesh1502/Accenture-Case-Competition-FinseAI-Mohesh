import { useEffect, useState } from 'react'
import api from '../api/client'
import type { FeedbackItem, IncidentSummary } from '../types'
import FeedbackWidget from '../components/feedback/FeedbackWidget'

export default function FeedbackPage() {
  const [history, setHistory] = useState<FeedbackItem[]>([])
  const [incidents, setIncidents] = useState<IncidentSummary[]>([])
  const [selectedIncident, setSelectedIncident] = useState('')

  const loadData = () => {
    api.get('/feedback/history').then((r) => setHistory(r.data)).catch(() => {})
    api.get('/kpis/incidents').then((r) => setIncidents(r.data)).catch(() => {})
  }

  useEffect(() => { loadData() }, [])

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h2 className="text-2xl font-black text-white">Feedback</h2>

      <div>
        <label className="text-xs font-bold uppercase tracking-wide text-[#555]">Select Incident</label>
        <select
          value={selectedIncident}
          onChange={(e) => setSelectedIncident(e.target.value)}
          className="mt-1 block w-full border border-[#333] bg-[#111] px-3 py-2 text-sm text-white focus:border-[#a100ff] focus:outline-none"
        >
          <option value="">Choose an incident...</option>
          {incidents.map((inc) => (
            <option key={inc.id} value={inc.id}>
              {inc.kpi_id} — {inc.pct_change.toFixed(1)}% ({inc.severity})
            </option>
          ))}
        </select>
      </div>

      {selectedIncident && (
        <FeedbackWidget incidentId={selectedIncident} onSubmitted={loadData} />
      )}

      <div>
        <h3 className="mb-3 text-lg font-black text-white">Feedback History</h3>
        {history.length === 0 ? (
          <p className="text-sm text-[#555]">No feedback submitted yet</p>
        ) : (
          <div className="divide-y divide-[#1a1a1a]">
            {history.map((f) => (
              <div key={f.id} className="flex items-center justify-between border border-[#1a1a1a] bg-[#0a0a0a] p-3">
                <div>
                  <span className="text-sm font-bold text-white">{f.feedback_type}</span>
                  <span className="ml-2 text-xs text-[#555]">{f.incident_id.slice(0, 8)}</span>
                </div>
                <div className="flex items-center gap-2">
                  {f.narrative_rating != null && (
                    <span className="text-xs text-[#a100ff]">{f.narrative_rating}/5</span>
                  )}
                  <span className="text-xs text-[#555]">
                    {new Date(f.created_at).toLocaleString()}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
