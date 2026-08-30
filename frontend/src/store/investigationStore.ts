import { create } from 'zustand'
import api from '../api/client'
import type { DriverRow, EvidenceRow } from '../types'

interface InvestigationState {
  drivers: DriverRow[]
  evidence: EvidenceRow[]
  shapData: { features: string[]; shap_values: number[]; base_value: number } | null
  loading: boolean
  fetchDrivers: (incidentId: string) => Promise<void>
  fetchEvidence: (incidentId: string) => Promise<void>
  fetchShap: (incidentId: string) => Promise<void>
}

export const useInvestigationStore = create<InvestigationState>((set) => ({
  drivers: [],
  evidence: [],
  shapData: null,
  loading: false,

  fetchDrivers: async (incidentId) => {
    set({ loading: true })
    const res = await api.get(`/investigation/${incidentId}/drivers`)
    set({ drivers: res.data, loading: false })
  },

  fetchEvidence: async (incidentId) => {
    const res = await api.get(`/investigation/${incidentId}/evidence`)
    set({ evidence: res.data })
  },

  fetchShap: async (incidentId) => {
    const res = await api.get(`/investigation/${incidentId}/shap`)
    set({ shapData: res.data })
  },
}))
