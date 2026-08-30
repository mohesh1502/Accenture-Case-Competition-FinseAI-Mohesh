import { useEffect, useState, useMemo } from 'react'
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import api from '../api/client'

interface TableInfo {
  label: string
  total_rows: number
  columns: string[]
  date_range: { min: string | null; max: string | null }
  sample: Record<string, unknown>[]
}

type ExplorerData = Record<string, TableInfo>

const TABLE_KEYS = ['orders', 'web_analytics', 'inventory', 'marketing_spend']

const CHART_COLORS = ['#a100ff', '#8b00db', '#7400b8', '#5c0095', '#460073', '#d4c4ff', '#b494ff', '#9b5fff']

function getNumericColumns(table: TableInfo): string[] {
  if (!table.sample.length) return []
  return table.columns.filter((col) => {
    const val = table.sample[0][col]
    return typeof val === 'number'
  })
}

function getCategoricalColumns(table: TableInfo): string[] {
  if (!table.sample.length) return []
  return table.columns.filter((col) => {
    const val = table.sample[0][col]
    return typeof val === 'string' && col !== 'id' && !col.endsWith('_id')
  })
}

export default function DataExplorerPage() {
  const [data, setData] = useState<ExplorerData | null>(null)
  const [activeTab, setActiveTab] = useState(TABLE_KEYS[0])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [chartCol, setChartCol] = useState('')
  const [pieCol, setPieCol] = useState('')

  useEffect(() => {
    api
      .get('/admin/data-explorer')
      .then((r) => setData(r.data))
      .catch(() => setError('Failed to load data. Is the backend running?'))
      .finally(() => setLoading(false))
  }, [])

  const table = data?.[activeTab]

  // Reset chart selections when tab changes
  useEffect(() => {
    if (!table) return
    const numCols = getNumericColumns(table)
    const catCols = getCategoricalColumns(table)
    setChartCol(numCols[0] ?? '')
    setPieCol(catCols[0] ?? '')
  }, [activeTab, table])

  // Pie chart distribution data
  const pieData = useMemo(() => {
    if (!table || !pieCol) return []
    const counts: Record<string, number> = {}
    table.sample.forEach((row) => {
      const key = String(row[pieCol] ?? 'null')
      counts[key] = (counts[key] || 0) + 1
    })
    return Object.entries(counts)
      .map(([name, value]) => ({ name, value }))
      .sort((a, b) => b.value - a.value)
      .slice(0, 8)
  }, [table, pieCol])

  if (loading)
    return (
      <div className="flex items-center justify-center py-20">
        <div className="h-5 w-5 animate-spin border-2 border-[#333] border-t-[#a100ff]" />
      </div>
    )

  if (error) return <p className="py-10 text-center text-red-400">{error}</p>
  if (!data) return null

  const numericCols = table ? getNumericColumns(table) : []
  const categoricalCols = table ? getCategoricalColumns(table) : []

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-black text-white">Data Explorer</h2>
        <p className="mt-1 text-sm text-[#666]">Browse raw dataset tables</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-px bg-[#1a1a1a]">
        {TABLE_KEYS.map((key) => (
          <button
            key={key}
            onClick={() => setActiveTab(key)}
            className={`flex-1 py-3 text-sm font-bold transition-colors ${
              activeTab === key
                ? 'bg-[#a100ff] text-white'
                : 'bg-[#0a0a0a] text-[#666] hover:text-white'
            }`}
          >
            {data[key]?.label || key}
            <span className={`ml-1.5 text-xs ${activeTab === key ? 'text-white/70' : 'text-[#444]'}`}>
              ({(data[key]?.total_rows || 0).toLocaleString()})
            </span>
          </button>
        ))}
      </div>

      {/* Stats */}
      {table && (
        <div className="grid grid-cols-3 gap-px bg-[#1a1a1a]">
          <div className="bg-[#0a0a0a] p-4">
            <p className="text-2xl font-black text-white">{table.total_rows.toLocaleString()}</p>
            <p className="text-xs text-[#555] uppercase tracking-wide">Rows</p>
          </div>
          <div className="bg-[#0a0a0a] p-4">
            <p className="text-2xl font-black text-white">{table.columns.length}</p>
            <p className="text-xs text-[#555] uppercase tracking-wide">Columns</p>
          </div>
          <div className="bg-[#0a0a0a] p-4">
            {table.date_range.min ? (
              <>
                <p className="text-sm font-bold text-white">{table.date_range.min} &mdash; {table.date_range.max}</p>
                <p className="text-xs text-[#555] uppercase tracking-wide">Date Range</p>
              </>
            ) : (
              <p className="text-sm text-[#555]">No date range</p>
            )}
          </div>
        </div>
      )}

      {/* Charts */}
      {table && table.sample.length > 0 && (
        <div className="grid gap-px bg-[#1a1a1a] lg:grid-cols-2">
          {/* Bar Chart */}
          <div className="bg-[#0a0a0a] p-4">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-xs font-black uppercase tracking-widest text-[#555]">Bar Chart</h3>
              {numericCols.length > 0 && (
                <select
                  value={chartCol}
                  onChange={(e) => setChartCol(e.target.value)}
                  className="border border-[#333] bg-[#111] px-2 py-1 text-xs text-white focus:border-[#a100ff] focus:outline-none"
                >
                  {numericCols.map((col) => (
                    <option key={col} value={col}>{col}</option>
                  ))}
                </select>
              )}
            </div>
            {chartCol ? (
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={table.sample.slice(0, 15).map((r, i) => ({ ...r, __idx: i + 1 }))}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1a1a1a" />
                  <XAxis dataKey="__idx" fontSize={10} stroke="#555" />
                  <YAxis fontSize={10} stroke="#555" />
                  <Tooltip
                    contentStyle={{ background: '#111', border: '1px solid #333', color: '#fff' }}
                    labelStyle={{ color: '#888' }}
                    formatter={(v: number) => [v.toLocaleString(), chartCol]}
                  />
                  <Bar dataKey={chartCol} fill="#a100ff" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <p className="py-10 text-center text-xs text-[#555]">No numeric columns available</p>
            )}
          </div>

          {/* Pie Chart */}
          <div className="bg-[#0a0a0a] p-4">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-xs font-black uppercase tracking-widest text-[#555]">Distribution</h3>
              {categoricalCols.length > 0 && (
                <select
                  value={pieCol}
                  onChange={(e) => setPieCol(e.target.value)}
                  className="border border-[#333] bg-[#111] px-2 py-1 text-xs text-white focus:border-[#a100ff] focus:outline-none"
                >
                  {categoricalCols.map((col) => (
                    <option key={col} value={col}>{col}</option>
                  ))}
                </select>
              )}
            </div>
            {pieData.length > 0 ? (
              <div className="flex items-center">
                <ResponsiveContainer width="60%" height={220}>
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      dataKey="value"
                      stroke="#000"
                      strokeWidth={2}
                    >
                      {pieData.map((_, i) => (
                        <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={{ background: '#111', border: '1px solid #333', color: '#fff' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
                <div className="w-[40%] space-y-1">
                  {pieData.map((d, i) => (
                    <div key={d.name} className="flex items-center gap-2">
                      <div className="h-2 w-2" style={{ background: CHART_COLORS[i % CHART_COLORS.length] }} />
                      <span className="truncate text-xs text-[#888]">{d.name}</span>
                      <span className="ml-auto text-xs font-bold text-[#555]">{d.value}</span>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <p className="py-10 text-center text-xs text-[#555]">No categorical columns available</p>
            )}
          </div>
        </div>
      )}

      {/* Table */}
      {table && table.sample.length > 0 && (
        <div className="overflow-x-auto border border-[#1a1a1a]">
          <table className="min-w-full text-sm">
            <thead>
              <tr className="border-b border-[#1a1a1a] bg-[#0a0a0a]">
                {table.columns.map((col) => (
                  <th key={col} className="whitespace-nowrap px-4 py-3 text-left text-xs font-bold uppercase tracking-wider text-[#555]">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#111]">
              {table.sample.map((row, i) => (
                <tr key={i} className="bg-black hover:bg-[#0a0a0a] transition-colors">
                  {table.columns.map((col) => (
                    <td key={col} className="whitespace-nowrap px-4 py-2.5 text-[#888]">
                      {row[col] == null ? <span className="text-[#333]">null</span> : String(row[col])}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {table && table.sample.length === 0 && (
        <p className="py-10 text-center text-[#555]">No data in this table yet.</p>
      )}
    </div>
  )
}
