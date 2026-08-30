import { create } from 'zustand'
import api from '../api/client'
import type { KPISummary, IncidentSummary } from '../types'

interface KPIState {
  kpis: KPISummary[]
  incidents: IncidentSummary[]
  loading: boolean
  fetchKPIs: () => Promise<void>
  fetchIncidents: () => Promise<void>
}

export const useKPIStore = create<KPIState>((set) => ({
  kpis: [],
  incidents: [],
  loading: false,

  fetchKPIs: async () => {
    set({ loading: true })
    const res = await api.get('/kpis')
    set({ kpis: res.data, loading: false })
  },

  fetchIncidents: async () => {
    const res = await api.get('/kpis/incidents')
    set({ incidents: res.data })
  },
}))
