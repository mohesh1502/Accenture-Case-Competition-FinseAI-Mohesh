import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { useState } from 'react'

const DEMO_USERS = [
  { email: 'ceo@demo.com', label: 'CEO', role: 'Executive', desc: 'Full KPI dashboard, narratives, actions' },
  { email: 'analyst@demo.com', label: 'Analyst', role: 'Analyst', desc: 'Deep-dive, SQL evidence, SHAP charts' },
  { email: 'west.manager@demo.com', label: 'West Manager', role: 'Regional', desc: 'West region only, row-level filtering' },
  { email: 'east.manager@demo.com', label: 'East Manager', role: 'Regional', desc: 'East region only, row-level filtering' },
  { email: 'admin@demo.com', label: 'Admin', role: 'Admin', desc: 'Governance, telemetry, audit logs' },
]

export default function LoginPage() {
  const login = useAuthStore((s) => s.login)
  const navigate = useNavigate()
  const [loading, setLoading] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleLogin = async (email: string) => {
    setLoading(email)
    setError(null)
    try {
      await login(email, 'demo123')
      navigate('/home')
    } catch {
      setError('Login failed. Is the backend running?')
    } finally {
      setLoading(null)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-black">
      <div className="absolute top-0 left-0 h-1 w-full bg-[#a100ff]" />

      <div className="w-full max-w-2xl px-4">
        <div className="mb-12 text-center">
          <div className="mb-6 flex items-center justify-center gap-2">
            <svg className="h-8 w-8 text-[#a100ff]" viewBox="0 0 24 24" fill="currentColor">
              <path d="M13.025 1L2 13h7.5L8 23l12.975-13H13.5L15 1z" />
            </svg>
          </div>
          <h1 className="text-4xl font-black text-white tracking-tight">BUSINESS<span className="text-[#a100ff]">INTELLIGENCE</span></h1>
          <p className="mt-3 text-sm text-[#666] tracking-wide uppercase">KPI Intelligence-to-Action Platform</p>
        </div>

        {error && (
          <div className="mb-6 border border-red-900 bg-red-950/50 p-3 text-center text-sm text-red-400">
            {error}
          </div>
        )}

        <div className="grid gap-px sm:grid-cols-2 bg-[#222]">
          {DEMO_USERS.map((u) => (
            <button
              key={u.email}
              onClick={() => handleLogin(u.email)}
              disabled={loading !== null}
              className="bg-[#0a0a0a] p-5 text-left transition-colors hover:bg-[#111] disabled:opacity-50"
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-white">{u.label}</span>
                <span className="text-xs font-medium text-[#a100ff]">{u.role}</span>
              </div>
              <p className="mt-2 text-xs text-[#666]">{u.desc}</p>
              {loading === u.email && (
                <p className="mt-2 text-xs text-[#a100ff]">Signing in...</p>
              )}
            </button>
          ))}
        </div>

        <p className="mt-6 text-center text-xs text-[#444]">
          All demo accounts use password: demo123
        </p>
      </div>
    </div>
  )
}
