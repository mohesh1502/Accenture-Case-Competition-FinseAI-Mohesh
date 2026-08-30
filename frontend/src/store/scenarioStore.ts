import { create } from 'zustand'
import api from '../api/client'
import type { Scenario } from '../types'
import { useKPIStore } from './kpiStore'

interface ScenarioState {
  scenarios: Scenario[]
  activeScenario: string | null
  loading: boolean
  fetchScenarios: () => Promise<void>
  activate: (id: string) => Promise<void>
  reset: () => Promise<void>
}

export const useScenarioStore = create<ScenarioState>((set) => ({
  scenarios: [],
  activeScenario: null,
  loading: false,

  fetchScenarios: async () => {
    try {
      const res = await api.get('/scenarios')
      set({ scenarios: res.data })
    } catch {
      // silently fail
    }
  },

  activate: async (id) => {
    set({ loading: true })
    try {
      await api.post(`/scenarios/${id}/activate`)
      set({ activeScenario: id, loading: false })
      // Re-fetch all dashboard data after scenario change
      const { fetchKPIs, fetchIncidents } = useKPIStore.getState()
      await Promise.all([fetchKPIs(), fetchIncidents()])
    } catch {
      set({ loading: false })
    }
  },

  reset: async () => {
    set({ loading: true })
    try {
      await api.post('/scenarios/reset')
      set({ activeScenario: null, loading: false })
      // Re-fetch all dashboard data after reset
      const { fetchKPIs, fetchIncidents } = useKPIStore.getState()
      await Promise.all([fetchKPIs(), fetchIncidents()])
    } catch {
      set({ loading: false })
    }
  },
}))
