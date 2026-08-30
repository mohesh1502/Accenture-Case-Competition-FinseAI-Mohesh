const METHOD_STYLES: Record<string, { bg: string; text: string; label: string }> = {
  sql: { bg: 'bg-blue-900/30', text: 'text-blue-400', label: 'SQL' },
  stat: { bg: 'bg-green-900/30', text: 'text-green-400', label: 'STAT' },
  ml: { bg: 'bg-purple-900/30', text: 'text-purple-400', label: 'ML' },
  shap: { bg: 'bg-orange-900/30', text: 'text-orange-400', label: 'SHAP' },
  llm: { bg: 'bg-pink-900/30', text: 'text-pink-400', label: 'LLM' },
  rule_engine: { bg: 'bg-[#1a1a1a]', text: 'text-[#888]', label: 'RULE' },
}

export default function MethodBadge({ method }: { method: string }) {
  const key = method.toLowerCase()
  const style = METHOD_STYLES[key] ?? { bg: 'bg-[#1a1a1a]', text: 'text-[#888]', label: method.toUpperCase() }
  return (
    <span className={`inline-flex items-center px-2 py-0.5 text-xs font-medium ${style.bg} ${style.text}`}>
      {style.label}
    </span>
  )
}
