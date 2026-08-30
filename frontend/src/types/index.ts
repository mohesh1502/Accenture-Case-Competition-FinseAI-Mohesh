export interface UserProfile {
  id: string
  email: string
  display_name: string
  role: 'executive' | 'analyst' | 'regional_manager' | 'admin'
  region: string | null
}

export interface KPISummary {
  kpi_id: string
  display_name: string
  description: string
  latest_value: number | null
  pct_change: number | null
  is_anomaly: boolean
  confidence_score: number | null
  snapshot_time: string | null
}

export interface IncidentSummary {
  id: string
  kpi_id: string
  detected_at: string
  severity: 'low' | 'medium' | 'high' | 'critical'
  movement_direction: 'up' | 'down'
  pct_change: number
  abs_impact: number
  status: string
  scenario_tag: string | null
}

export interface DriverRow {
  id: string
  driver_dimension: string
  driver_value: string
  contribution_pct: number
  contribution_abs: number
  analysis_method: string
  confidence_contribution: number | null
  shap_value: number | null
  method_count: number
}

export interface EvidenceRow {
  id: string
  evidence_type: string
  title: string
  content_json: Record<string, unknown>
  method_label: string
  source_tables: string[]
  computed_at: string
}

export interface NarrativeData {
  abstained: boolean
  confidence_score: number
  abstention_reason?: string
  narrative?: {
    headline: string
    explanation_paragraphs: string[]
    key_drivers: string[]
    confidence_note: string
    data_as_of: string
    generated_by: string
    evidence_ids: string[]
  }
  llm_meta?: {
    model: string
    input_tokens: number
    output_tokens: number
    cached_tokens?: number
    cost_usd: number
    latency_ms: number
  }
}

export interface ActionItem {
  id: string
  lever: string
  action_text: string
  action_type: 'immediate' | 'short_term' | 'strategic'
  owner_role: string
  priority_score: number
  monitoring_kpis: string[]
  generated_by: 'rule_engine' | 'llm'
}

export interface KPIDefinitionFull {
  kpi_id: string
  display_name: string
  description: string
  formula_sql: string
  owner_team: string
  freshness_sla_minutes: number
  material_threshold_pct: number
  drivers: Array<{ dimension: string; weight: number }>
  access_roles: Record<string, string | null>
}

export interface DataSourceInfo {
  source_name: string
  last_ingested_at: string | null
  sla_minutes: number
  is_stale: boolean
  staleness_minutes: number | null
  null_rate_pct: number
  record_count_last_batch: number
  checked_at: string
}

export interface LLMCallEntry {
  id: string
  llm_model: string
  llm_purpose: string
  input_tokens: number
  output_tokens: number
  cached_tokens: number
  cost_usd: number | null
  latency_ms: number
  created_at: string
}

export interface TelemetrySummary {
  period: string
  total_requests: number
  llm_calls: number
  total_llm_cost_usd: number
  avg_latency_ms: number
  total_input_tokens: number
  total_output_tokens: number
  total_cached_tokens: number
}

export interface AuditEntry {
  id: string
  event_type: string
  user_id: string | null
  resource_type: string | null
  resource_id: string | null
  latency_ms: number | null
  created_at: string
  extra_context: Record<string, unknown> | null
}

export interface FeedbackItem {
  id: string
  incident_id: string
  feedback_type: string
  narrative_rating: number | null
  created_at: string
}

export interface Scenario {
  id: string
  name: string
  description: string
}
