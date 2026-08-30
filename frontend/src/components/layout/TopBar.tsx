import { useAuthStore } from '../../store/authStore'
import { useScenarioStore } from '../../store/scenarioStore'
import RoleIndicator from './RoleIndicator'
import { useEffect } from 'react'

export default function TopBar() {
  const user = useAuthStore((s) => s.user)
  const { scenarios, activeScenario, loading, fetchScenarios, activate, reset } = useScenarioStore()

  useEffect(() => {
    fetchScenarios()
  }, [fetchScenarios])

  return (
    <header className="flex h-14 items-center justify-between border-b border-[#1a1a1a] bg-black px-6">
      <div className="flex items-center gap-4">
        <h1 className="text-sm font-semibold text-white">FINSE AI</h1>
        <RoleIndicator />
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <label className="text-xs text-[#666]">Scenario:</label>
          {loading && (
            <span className="flex items-center gap-1 text-xs text-[#a100ff]">
              <span className="inline-block h-1.5 w-1.5 animate-pulse bg-[#a100ff]" />
              Loading...
            </span>
          )}
          <select
            value={activeScenario ?? ''}
            onChange={(e) => {
              const val = e.target.value
              if (val) activate(val)
              else reset()
            }}
            disabled={loading}
            className="border border-[#333] bg-[#111] px-3 py-1.5 text-xs text-white focus:border-[#a100ff] focus:outline-none disabled:opacity-50"
          >
            <option value="">Baseline</option>
            {scenarios.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </div>

        {user && (
          <span className="text-sm text-[#888]">{user.display_name}</span>
        )}
      </div>
    </header>
  )
}
