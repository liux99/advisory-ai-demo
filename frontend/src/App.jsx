import React, { useMemo, useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

function Card({ title, children }) {
  return (
    <div style={{ border: '1px solid #ddd', borderRadius: 10, padding: 16, marginBottom: 16 }}>
      <div style={{ fontWeight: 700, marginBottom: 8 }}>{title}</div>
      {children}
    </div>
  )
}

export default function App() {
  const [question, setQuestion] = useState('What is the principle of least privilege?')
  const [loading, setLoading] = useState(false)
  const [answer, setAnswer] = useState('')
  const [citations, setCitations] = useState([])
  const [error, setError] = useState('')

  const curl = useMemo(() => {
    return `curl -s ${API_BASE}/health | jq .`
  }, [])

  async function onIngest() {
    setError('')
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/ingest`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
      })
      if (!res.ok) {
        const text = await res.text()
        throw new Error(text)
      }
      const data = await res.json()
      setAnswer(`Indexed ${data.documents_indexed} documents and ${data.chunks_indexed} chunks.`)
      setCitations([])
    } catch (e) {
      setError(e.message || String(e))
    } finally {
      setLoading(false)
    }
  }

  async function onAsk() {
    setError('')
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, top_k: 5 }),
      })
      if (!res.ok) {
        const text = await res.text()
        throw new Error(text)
      }
      const data = await res.json()
      setAnswer(data.answer)
      setCitations(data.citations || [])
    } catch (e) {
      setError(e.message || String(e))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 980, margin: '24px auto', padding: 16, fontFamily: 'system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial' }}>
      <h1 style={{ marginBottom: 8 }}>AI Advisory RAG Demo (Local)</h1>
      <p style={{ marginTop: 0, color: '#333' }}>
        A simple, local end-to-end demo of an enterprise <b>AI Advisory</b> project: ingestion → vector search → grounded chat with citations.
      </p>

      <Card title="1) Start / Index">
        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
          <button onClick={onIngest} disabled={loading} style={{ padding: '10px 14px' }}>
            {loading ? 'Working…' : 'Ingest sample docs'}
          </button>
          <div style={{ fontSize: 12, color: '#555' }}>
            Tip: Ollama needs a chat model and an embedding model. See README.
          </div>
        </div>
      </Card>

      <Card title="2) Ask a question">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          rows={4}
          style={{ width: '100%', padding: 10, borderRadius: 8, border: '1px solid #ddd' }}
        />
        <div style={{ marginTop: 10, display: 'flex', gap: 12, alignItems: 'center' }}>
          <button onClick={onAsk} disabled={loading} style={{ padding: '10px 14px' }}>
            {loading ? 'Thinking…' : 'Ask'}
          </button>
          <span style={{ fontSize: 12, color: '#555' }}>API health check: <code>{curl}</code></span>
        </div>
      </Card>

      {error ? (
        <Card title="Error">
          <pre style={{ whiteSpace: 'pre-wrap', color: '#b00020' }}>{error}</pre>
        </Card>
      ) : null}

      {answer ? (
        <Card title="Answer">
          <div style={{ whiteSpace: 'pre-wrap', lineHeight: 1.4 }}>{answer}</div>
        </Card>
      ) : null}

      {citations?.length ? (
        <Card title="Citations">
          <ol>
            {citations.map((c, idx) => (
              <li key={idx} style={{ marginBottom: 12 }}>
                <div style={{ fontWeight: 600 }}>{c.source}</div>
                <div style={{ fontSize: 12, color: '#555' }}>
                  chunk: {c.chunk_id} • score: {c.score.toFixed(3)}
                </div>
                <pre style={{ whiteSpace: 'pre-wrap', background: '#f7f7f7', padding: 10, borderRadius: 8 }}>
                  {c.excerpt}
                </pre>
              </li>
            ))}
          </ol>
        </Card>
      ) : null}

      <div style={{ fontSize: 12, color: '#666', marginTop: 24 }}>
        Repo showcases layers: UI (React) → API (FastAPI) → Vector DB (Qdrant) → LLM/Embeddings (Ollama).
      </div>
    </div>
  )
}
