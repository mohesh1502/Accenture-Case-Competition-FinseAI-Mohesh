import { useState, useRef, useEffect } from 'react'

interface Props {
  onSubmit: (question: string) => void
  loading: boolean
  suggestions: string[]
}

export default function QuestionInput({ onSubmit, loading, suggestions }: Props) {
  const [question, setQuestion] = useState('')
  const inputRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => { inputRef.current?.focus() }, [])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (question.trim() && !loading) { onSubmit(question.trim()); setQuestion('') }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSubmit(e) }
  }

  return (
    <div className="space-y-3">
      <form onSubmit={handleSubmit}>
        <div className="border border-[#1a1a1a] bg-[#0a0a0a] focus-within:border-[#a100ff]">
          <textarea
            ref={inputRef}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask anything about your business data..."
            rows={2}
            className="w-full resize-none bg-transparent px-4 pt-4 pb-2 text-sm text-white placeholder-[#555] focus:outline-none"
            disabled={loading}
          />
          <div className="flex items-center justify-between border-t border-[#1a1a1a] px-3 py-2">
            <span className="text-xs text-[#555]">
              {loading ? (
                <span className="flex items-center gap-1.5 text-[#a100ff]">
                  <span className="inline-block h-1.5 w-1.5 animate-pulse bg-[#a100ff]" />
                  <span className="inline-block h-1.5 w-1.5 animate-pulse bg-[#a100ff]" style={{ animationDelay: '0.2s' }} />
                  <span className="inline-block h-1.5 w-1.5 animate-pulse bg-[#a100ff]" style={{ animationDelay: '0.4s' }} />
                  <span className="ml-1">Analyzing...</span>
                </span>
              ) : 'Enter to send'}
            </span>
            <button
              type="submit"
              disabled={loading || !question.trim()}
              className="bg-[#a100ff] px-4 py-1.5 text-xs font-bold text-white uppercase tracking-wide hover:bg-[#8b00db] disabled:opacity-30 transition-colors"
            >
              Send
            </button>
          </div>
        </div>
      </form>

      {suggestions.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {suggestions.map((s, i) => (
            <button
              key={i}
              onClick={() => { setQuestion(s); onSubmit(s) }}
              disabled={loading}
              className="border border-[#1a1a1a] bg-[#0a0a0a] px-3 py-1.5 text-xs text-[#888] transition-colors hover:border-[#a100ff] hover:text-[#a100ff] disabled:opacity-50"
            >
              {s}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
