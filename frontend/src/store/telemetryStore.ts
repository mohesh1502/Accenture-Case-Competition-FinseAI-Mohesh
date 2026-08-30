import { create } from 'zustand'
import api from '../api/client'
import type { TelemetrySummary, LLMCallEntry, AuditEntry } from '../types'

interface TelemetryState {
  summary: TelemetrySummary | null
  llmCalls: LLMCallEntry[]
  auditLog: AuditEntry[]
  loading: boolean
  fetchSummary: () => Promise<void>
  fetchLLMCalls: () => Promise<void>
  fetchAudit: () => Promise<void>
}

export const useTelemetryStore = create<TelemetryState>((set) => ({
  summary: null,
  llmCalls: [],
  auditLog: [],
  loading: false,

  fetchSummary: async () => {
    set({ loading: true })
    const res = await api.get('/telemetry/summary')
    set({ summary: res.data, loading: false })
  },

  fetchLLMCalls: async () => {
    const res = await api.get('/telemetry/llm-calls')
    set({ llmCalls: res.data })
  },

  fetchAudit: async () => {
    const res = await api.get('/telemetry/audit')
    set({ auditLog: res.data })
  },
}))
