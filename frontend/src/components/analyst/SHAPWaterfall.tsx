import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, ReferenceLine } from 'recharts'

interface ShapData {
  features: string[]
  shap_values: number[]
  base_value: number
}

export default function SHAPWaterfall({ data }: { data: ShapData }) {
  const items = data.features.map((f, i) => ({
    name: f,
    value: data.shap_values[i],
  })).sort((a, b) => Math.abs(b.value) - Math.abs(a.value)).slice(0, 10)

  return (
    <div className="border border-[#1a1a1a] bg-[#0a0a0a] p-4">
      <h4 className="mb-1 text-sm font-black uppercase tracking-wide text-[#555]">SHAP Feature Importance</h4>
      <p className="mb-3 text-xs text-[#555]">Base value: {data.base_value.toFixed(2)}</p>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={items} layout="vertical" margin={{ left: 100, right: 20 }}>
          <XAxis type="number" fontSize={11} stroke="#555" />
          <YAxis type="category" dataKey="name" width={90} fontSize={11} stroke="#555" />
          <Tooltip
            formatter={(v: number) => v.toFixed(4)}
            contentStyle={{ background: '#111', border: '1px solid #333', color: '#fff' }}
          />
          <ReferenceLine x={0} stroke="#555" />
          <Bar dataKey="value" radius={[0, 0, 0, 0]}>
            {items.map((e, i) => (
              <Cell key={i} fill={e.value >= 0 ? '#f97316' : '#a100ff'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
