import { useEffect, useState } from 'react'
import api from '../api/client'
import QuestionInput from '../components/ask/QuestionInput'
import AnswerCard from '../components/ask/AnswerCard'

interface Answer {
  answer: string
  intent: string | Record<string, unknown>
  routing?: string
  routing_explanation?: string
  evidence_ids?: string[]
  llm_meta?: Record<string, unknown>
}

export default function AskBIPage() {
  const [answers, setAnswers] = useState<Array<{ question: string; data: Answer; ts: number }>>([])
  const [suggestions, setSuggestions] = useState<string[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.get('/ask/suggestions').then((r) => setSuggestions(r.data)).catch(() => {})
  }, [])

  const handleAsk = async (question: string) => {
    setLoading(true)
    try {
      const res = await api.post('/ask', { question })
      setAnswers((prev) => [{ question, data: res.data, ts: Date.now() }, ...prev])
    } catch {
      setAnswers((prev) => [
        { question, data: { answer: 'Failed to get answer. Is the backend running?', intent: 'error', routing: 'none' }, ts: Date.now() },
        ...prev,
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h2 className="text-2xl font-black text-white">Ask FINSE</h2>
        <p className="mt-1 text-sm text-[#666]">Ask questions about your KPIs, revenue, trends, and more</p>
      </div>

      <QuestionInput onSubmit={handleAsk} loading={loading} suggestions={suggestions} />

      <div className="space-y-4">
        {answers.map((a, i) => (
          <div key={a.ts + i} className="space-y-3">
            <div className="flex justify-end">
              <div className="max-w-[80%] bg-[#a100ff] px-4 py-2.5 text-sm font-medium text-white">
                {a.question}
              </div>
            </div>
            <AnswerCard data={a.data} />
          </div>
        ))}
      </div>

      {answers.length === 0 && !loading && (
        <div className="py-16 text-center">
          <p className="text-sm text-[#555]">No conversations yet</p>
          <p className="mt-1 text-xs text-[#444]">Try asking a question or click a suggestion above</p>
        </div>
      )}
    </div>
  )
}
