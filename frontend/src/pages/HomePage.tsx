import { Link } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { useKPIStore } from '../store/kpiStore'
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
  return table.columns.filter((col) => typeof table.sample[0][col] === 'number')
}

function getCategoricalColumns(table: TableInfo): string[] {
  if (!table.sample.length) return []
  return table.columns.filter((col) => {
    const val = table.sample[0][col]
    return typeof val === 'string' && col !== 'id' && !col.endsWith('_id')
  })
}

const QUICK_LINKS = [
  { to: '/dashboard', label: 'Dashboard', desc: 'KPI monitoring & anomaly detection', icon: 'M3.75 6A2.25 2.25 0 016 3.75h2.25A2.25 2.25 0 0110.5 6v2.25a2.25 2.25 0 01-2.25 2.25H6a2.25 2.25 0 01-2.25-2.25V6zM3.75 15.75A2.25 2.25 0 016 13.5h2.25a2.25 2.25 0 012.25 2.25V18a2.25 2.25 0 01-2.25 2.25H6A2.25 2.25 0 013.75 18v-2.25zM13.5 6a2.25 2.25 0 012.25-2.25H18A2.25 2.25 0 0120.25 6v2.25A2.25 2.25 0 0118 10.5h-2.25a2.25 2.25 0 01-2.25-2.25V6zM13.5 15.75a2.25 2.25 0 012.25-2.25H18a2.25 2.25 0 012.25 2.25V18A2.25 2.25 0 0118 20.25h-2.25A2.25 2.25 0 0113.5 18v-2.25z' },
  { to: '/ask', label: 'Ask FINSE', desc: 'Natural language business questions', icon: 'M8.625 12a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H8.25m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H12m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 01-2.555-.337A5.972 5.972 0 015.41 20.97a5.969 5.969 0 01-.474-.065 4.48 4.48 0 00.978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25z' },
  { to: '/data', label: 'Data Explorer', desc: 'Browse raw tables & visualizations', icon: 'M20.25 6.375c0 2.278-3.694 4.125-8.25 4.125S3.75 8.653 3.75 6.375m16.5 0c0-2.278-3.694-4.125-8.25-4.125S3.75 4.097 3.75 6.375m16.5 0v11.25c0 2.278-3.694 4.125-8.25 4.125s-8.25-1.847-8.25-4.125V6.375m16.5 0v3.75m-16.5-3.75v3.75m16.5 0v3.75C20.25 16.153 16.556 18 12 18s-8.25-1.847-8.25-4.125v-3.75m16.5 0c0 2.278-3.694 4.125-8.25 4.125s-8.25-1.847-8.25-4.125' },
  { to: '/governance', label: 'Governance', desc: 'KPI contracts & data quality', icon: 'M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z' },
  { to: '/feedback', label: 'Feedback', desc: 'Rate & correct AI analysis', icon: 'M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.087.16 2.185.283 3.293.369V21l4.076-4.076a1.526 1.526 0 011.037-.443 48.282 48.282 0 005.68-.494c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0012 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018z' },
  { to: '/telemetry', label: 'Telemetry', desc: 'LLM costs, latency & audit trail', icon: 'M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z' },
]

export default function HomePage() {
  const user = useAuthStore((s) => s.user)
  const { kpis, incidents, fetchKPIs, fetchIncidents } = useKPIStore()
  const [explorerData, setExplorerData] = useState<ExplorerData | null>(null)
  const [activeTable, setActiveTable] = useState(TABLE_KEYS[0])
  const [chartCol, setChartCol] = useState('')
  const [pieCol, setPieCol] = useState('')

  useEffect(() => {
    fetchKPIs()
    fetchIncidents()
    api.get('/admin/data-explorer').then((r) => setExplorerData(r.data)).catch(() => {})
  }, [fetchKPIs, fetchIncidents])

  const table = explorerData?.[activeTable]

  useEffect(() => {
    if (!table) return
    const numCols = getNumericColumns(table)
    const catCols = getCategoricalColumns(table)
    setChartCol(numCols[0] ?? '')
    setPieCol(catCols[0] ?? '')
  }, [activeTable, table])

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

  const anomalyCount = kpis.filter((k) => k.is_anomaly).length
  const totalKpis = kpis.length
  const numericCols = table ? getNumericColumns(table) : []
  const categoricalCols = table ? getCategoricalColumns(table) : []
  const totalRows = explorerData ? Object.values(explorerData).reduce((sum, t) => sum + t.total_rows, 0) : 0

  return (
    <div className="space-y-0">
      {/* Hero */}
      <div className="relative -m-6 mb-0 overflow-hidden bg-black px-6 py-20">
        <div className="absolute inset-0 bg-gradient-to-br from-[#a100ff]/8 to-transparent" />
        <div className="relative max-w-3xl">
          <p className="text-sm font-medium text-[#a100ff] tracking-widest uppercase mb-4">Welcome back, {user?.display_name || 'User'}</p>
          <h1 className="text-5xl font-black text-white leading-[1.1] tracking-tight">
            INTELLIGENCE<br />
            TO <span className="text-[#a100ff]">&gt;</span>ACTION
          </h1>
          <p className="mt-6 max-w-lg text-[15px] leading-relaxed text-[#888]">
            Real-time KPI monitoring, AI-powered root cause analysis, and confidence-gated insights. From detection to decision in seconds.
          </p>
          <div className="mt-8 flex gap-3">
            <Link to="/dashboard" className="bg-[#a100ff] px-6 py-3 text-sm font-bold text-white tracking-wide uppercase hover:bg-[#8b00db] transition-colors">
              View Dashboard
            </Link>
            <Link to="/ask" className="border border-[#333] px-6 py-3 text-sm font-bold text-white tracking-wide uppercase hover:border-[#a100ff] hover:text-[#a100ff] transition-colors">
              Ask BI
            </Link>
          </div>
        </div>
      </div>

      {/* Stats bar */}
      <div className="border-y border-[#1a1a1a] -mx-6 px-6">
        <div className="grid grid-cols-5 divide-x divide-[#1a1a1a]">
          <div className="py-8 pr-6">
            <p className="text-3xl font-black text-white">{totalKpis}</p>
            <p className="mt-1 text-xs text-[#666] uppercase tracking-wide">KPIs Monitored</p>
          </div>
          <div className="py-8 px-6">
            <p className="text-3xl font-black text-[#a100ff]">{incidents.length}</p>
            <p className="mt-1 text-xs text-[#666] uppercase tracking-wide">Active Incidents</p>
          </div>
          <div className="py-8 px-6">
            <p className="text-3xl font-black text-white">{anomalyCount}</p>
            <p className="mt-1 text-xs text-[#666] uppercase tracking-wide">Anomalies</p>
          </div>
          <div className="py-8 px-6">
            <p className="text-3xl font-black text-white">{totalRows.toLocaleString()}</p>
            <p className="mt-1 text-xs text-[#666] uppercase tracking-wide">Data Records</p>
          </div>
          <div className="py-8 pl-6">
            <p className="text-3xl font-black text-white">5</p>
            <p className="mt-1 text-xs text-[#666] uppercase tracking-wide">Analysis Methods</p>
          </div>
        </div>
      </div>

      {/* Quick Navigation */}
      <div className="pt-12 -mx-6 px-6">
        <p className="text-xs font-medium text-[#a100ff] tracking-widest uppercase mb-2">Quick Access</p>
        <h2 className="text-2xl font-black text-white mb-6">Navigate</h2>

        <div className="grid grid-cols-3 gap-px bg-[#1a1a1a]">
          {QUICK_LINKS.map((item) => (
            <Link key={item.to} to={item.to} className="flex items-start gap-4 bg-black p-6 transition-colors hover:bg-[#0a0a0a] group">
              <svg className="mt-0.5 h-5 w-5 flex-shrink-0 text-[#555] group-hover:text-[#a100ff] transition-colors" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" d={item.icon} />
              </svg>
              <div>
                <h3 className="text-sm font-bold text-white group-hover:text-[#a100ff] transition-colors">{item.label}</h3>
                <p className="mt-1 text-xs text-[#555]">{item.desc}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* Data Explorer Section */}
      {explorerData && (
        <div className="pt-12 -mx-6 px-6">
          <div className="flex items-center justify-between mb-6">
            <div>
              <p className="text-xs font-medium text-[#a100ff] tracking-widest uppercase mb-2">Data Overview</p>
              <h2 className="text-2xl font-black text-white">Data Explorer</h2>
            </div>
            <Link to="/data" className="border border-[#333] px-4 py-2 text-xs font-bold text-white uppercase tracking-wide hover:border-[#a100ff] hover:text-[#a100ff] transition-colors">
              View All Data &gt;
            </Link>
          </div>

          {/* Table tabs */}
          <div className="flex gap-px bg-[#1a1a1a]">
            {TABLE_KEYS.map((key) => (
              <button
                key={key}
                onClick={() => setActiveTable(key)}
                className={`flex-1 py-3 text-sm font-bold transition-colors ${
                  activeTable === key
                    ? 'bg-[#a100ff] text-white'
                    : 'bg-[#0a0a0a] text-[#666] hover:text-white'
                }`}
              >
                {explorerData[key]?.label || key}
                <span className={`ml-1.5 text-xs ${activeTable === key ? 'text-white/70' : 'text-[#444]'}`}>
                  ({(explorerData[key]?.total_rows || 0).toLocaleString()})
                </span>
              </button>
            ))}
          </div>

          {/* Table stats */}
          {table && (
            <div className="grid grid-cols-3 gap-px bg-[#1a1a1a] mt-px">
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
            <div className="grid gap-px bg-[#1a1a1a] lg:grid-cols-2 mt-px">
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
                  <ResponsiveContainer width="100%" height={200}>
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
                  <p className="py-10 text-center text-xs text-[#555]">No numeric columns</p>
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
                    <ResponsiveContainer width="60%" height={200}>
                      <PieChart>
                        <Pie
                          data={pieData}
                          cx="50%"
                          cy="50%"
                          outerRadius={70}
                          dataKey="value"
                          stroke="#000"
                          strokeWidth={2}
                        >
                          {pieData.map((_, i) => (
                            <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip contentStyle={{ background: '#111', border: '1px solid #333', color: '#fff' }} />
                      </PieChart>
                    </ResponsiveContainer>
                    <div className="w-[40%] space-y-1">
                      {pieData.map((d, i) => (
                        <div key={d.name} className="flex items-center gap-2">
                          <div className="h-2 w-2 flex-shrink-0" style={{ background: CHART_COLORS[i % CHART_COLORS.length] }} />
                          <span className="truncate text-xs text-[#888]">{d.name}</span>
                          <span className="ml-auto text-xs font-bold text-[#555]">{d.value}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                ) : (
                  <p className="py-10 text-center text-xs text-[#555]">No categorical columns</p>
                )}
              </div>
            </div>
          )}

          {/* Sample table preview */}
          {table && table.sample.length > 0 && (
            <div className="overflow-x-auto border border-[#1a1a1a] mt-px">
              <table className="min-w-full text-sm">
                <thead>
                  <tr className="border-b border-[#1a1a1a] bg-[#0a0a0a]">
                    {table.columns.slice(0, 6).map((col) => (
                      <th key={col} className="whitespace-nowrap px-4 py-3 text-left text-xs font-bold uppercase tracking-wider text-[#555]">
                        {col}
                      </th>
                    ))}
                    {table.columns.length > 6 && (
                      <th className="px-4 py-3 text-left text-xs text-[#555]">+{table.columns.length - 6} more</th>
                    )}
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#111]">
                  {table.sample.slice(0, 5).map((row, i) => (
                    <tr key={i} className="bg-black hover:bg-[#0a0a0a] transition-colors">
                      {table.columns.slice(0, 6).map((col) => (
                        <td key={col} className="whitespace-nowrap px-4 py-2.5 text-[#888]">
                          {row[col] == null ? <span className="text-[#333]">null</span> : String(row[col])}
                        </td>
                      ))}
                      {table.columns.length > 6 && <td className="px-4 py-2.5 text-[#555]">...</td>}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Platform Capabilities */}
      <div className="pt-12 -mx-6 px-6 pb-6">
        <p className="text-xs font-medium text-[#a100ff] tracking-widest uppercase mb-2">Platform Capabilities</p>
        <h2 className="text-2xl font-black text-white mb-8">What this platform does</h2>

        <div className="grid grid-cols-3 gap-px bg-[#1a1a1a]">
          {[
            { title: 'KPI Monitoring', desc: 'Track revenue, orders, conversion, AOV, and gross margin with real-time anomaly detection against material thresholds.', link: '/dashboard' },
            { title: 'Root Cause Analysis', desc: '5-method driver analysis: contribution decomposition, segmentation, regression, gradient boosting, and SHAP explainability.', link: '/dashboard' },
            { title: 'AI-Powered Insights', desc: 'Natural language narratives generated by Gemini, gated by a 5-component confidence score to prevent unreliable analysis.', link: '/ask' },
            { title: 'Data Governance', desc: 'KPI contracts, data freshness monitoring, source lineage tracking, and role-based access control across 4 user roles.', link: '/governance' },
            { title: 'Scenario Simulation', desc: '4 pre-built scenarios: multi-factor revenue drop, low confidence abstention, sparse history, and RBAC security demo.', link: '/dashboard' },
            { title: 'Full Observability', desc: 'LLM cost tracking, latency monitoring, audit trail logging, and complete telemetry of every system decision.', link: '/telemetry' },
          ].map((item) => (
            <Link key={item.title} to={item.link} className="bg-black p-8 transition-colors hover:bg-[#0a0a0a] group">
              <h3 className="text-base font-bold text-white group-hover:text-[#a100ff] transition-colors">{item.title}</h3>
              <p className="mt-3 text-sm leading-relaxed text-[#666]">{item.desc}</p>
              <span className="mt-4 inline-block text-xs font-bold text-[#a100ff] uppercase tracking-wide">Explore &gt;</span>
            </Link>
          ))}
        </div>
      </div>
    </div>
  )
}
