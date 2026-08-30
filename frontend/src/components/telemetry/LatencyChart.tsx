import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import type { LLMCallEntry } from '../../types'

export default function LatencyChart({ calls }: { calls: LLMCallEntry[] }) {
  const data = calls.slice(0, 20).map((c) => ({
    id: c.id.slice(0, 6),
    latency: c.latency_ms,
    purpose: c.llm_purpose,
  }))

  if (data.length === 0) return <p className="text-sm text-[#555]">No LLM calls recorded</p>

  return (
    <div className="border border-[#1a1a1a] bg-[#0a0a0a] p-4">
      <h4 className="mb-3 text-sm font-black uppercase tracking-wide text-[#555]">LLM Call Latency (ms)</h4>
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1a1a1a" />
          <XAxis dataKey="id" fontSize={10} stroke="#555" />
          <YAxis fontSize={10} stroke="#555" />
          <Tooltip content={({ payload }) => {
            const d = payload?.[0]?.payload
            if (!d) return null
            return (
              <div className="border border-[#333] bg-[#111] p-2 text-xs text-white">
                <p>{d.purpose}</p>
                <p className="font-bold text-[#a100ff]">{d.latency}ms</p>
              </div>
            )
          }} />
          <Bar dataKey="latency" fill="#a100ff" radius={[0, 0, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
