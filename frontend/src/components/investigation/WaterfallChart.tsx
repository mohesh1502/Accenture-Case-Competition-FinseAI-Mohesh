import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, ReferenceLine } from 'recharts'
import type { DriverRow } from '../../types'

export default function WaterfallChart({ drivers }: { drivers: DriverRow[] }) {
  const data = drivers.slice(0, 8).map((d) => ({
    name: `${d.driver_dimension}: ${d.driver_value}`,
    value: d.contribution_pct,
  }))

  if (data.length === 0) return null

  return (
    <div className="border border-[#1a1a1a]">
      <div className="border-b border-[#1a1a1a] bg-[#0a0a0a] px-5 py-3">
        <h4 className="text-sm font-black text-white">Driver Contributions</h4>
      </div>
      <div className="bg-black p-4">
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={data} layout="vertical" margin={{ left: 120, right: 20 }}>
            <XAxis type="number" tickFormatter={(v: number) => `${v}%`} fontSize={11} stroke="#555" />
            <YAxis type="category" dataKey="name" width={110} fontSize={11} stroke="#555" />
            <Tooltip
              formatter={(v: number) => `${v.toFixed(1)}%`}
              contentStyle={{ background: '#111', border: '1px solid #333', color: '#fff' }}
              labelStyle={{ color: '#888' }}
            />
            <ReferenceLine x={0} stroke="#333" />
            <Bar dataKey="value" radius={0}>
              {data.map((entry, i) => (
                <Cell key={i} fill={entry.value < 0 ? '#ef4444' : '#10b981'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
