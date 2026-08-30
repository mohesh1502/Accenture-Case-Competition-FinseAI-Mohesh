import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'

interface DataPoint {
  snapshot_time: string
  value: number
}

export default function TrendChart({ data, label }: { data: DataPoint[]; label: string }) {
  const formatted = data.map((d) => ({
    time: new Date(d.snapshot_time).toLocaleDateString(),
    value: d.value,
  }))

  return (
    <div className="border border-[#1a1a1a] bg-[#0a0a0a] p-4">
      <h4 className="mb-3 text-sm font-black uppercase tracking-wide text-[#555]">{label} — Trend</h4>
      <ResponsiveContainer width="100%" height={240}>
        <LineChart data={formatted}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1a1a1a" />
          <XAxis dataKey="time" fontSize={10} stroke="#555" />
          <YAxis fontSize={10} stroke="#555" />
          <Tooltip
            contentStyle={{ background: '#111', border: '1px solid #333', color: '#fff' }}
            labelStyle={{ color: '#888' }}
          />
          <Line type="monotone" dataKey="value" stroke="#a100ff" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
