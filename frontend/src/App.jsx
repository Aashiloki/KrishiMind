import { useState, useRef, useEffect } from 'react'
import './index.css'

const AGENTS = [
  { name: 'Orchestrator', icon: '🧠', color: '#27ae60' },
  { name: 'Weather',      icon: '⛅', color: '#3498db' },
  { name: 'Agronomist',  icon: '🌾', color: '#e67e22' },
  { name: 'Market',      icon: '📈', color: '#9b59b6' },
]

const LOADING_MSGS = [
  'Orchestrator analyzing intent…',
  'Connecting to MCP Server…',
  'Agronomist processing data…',
  'Preparing your response…',
]

const CHIPS = [
  { label: 'Weather in Punjab', icon: '⛅' },
  { label: 'Mandi price for wheat', icon: '📈' },
  { label: 'Fertilizer for rice (pH 6.2, N=80, P=30, K=20)', icon: '🌾' },
]

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Namaste! 🙏 I am KrishiMind, your AI agricultural advisor.\n\nAsk me about weather, Mandi prices, or NPK fertilizer recommendations.',
    },
  ])
  const [input, setInput]       = useState('')
  const [loading, setLoading]   = useState(false)
  const [agentIdx, setAgentIdx] = useState(-1)
  const [msgIdx, setMsgIdx]     = useState(0)
  const bottomRef               = useRef(null)

  // Auto-scroll on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  // Cycle agent pipeline animation while loading
  useEffect(() => {
    if (!loading) { setAgentIdx(-1); return }
    setAgentIdx(0); setMsgIdx(0)
    const id = setInterval(() => {
      setAgentIdx(p => (p + 1) % AGENTS.length)
      setMsgIdx(p => (p + 1) % LOADING_MSGS.length)
    }, 1600)
    return () => clearInterval(id)
  }, [loading])

  const send = async (text) => {
    if (!text.trim() || loading) return
    setMessages(p => [...p, { role: 'user', content: text }])
    setInput('')
    setLoading(true)
    try {
      const res = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Server error')
      setMessages(p => [...p, { role: 'assistant', content: data.reply }])
    } catch (err) {
      const msg = err.message.includes('fetch')
        ? 'Cannot reach the backend. Make sure uvicorn is running on port 8000.'
        : err.message
      setMessages(p => [...p, { role: 'assistant', content: `⚠️ ${msg}` }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="root">
      {/* ── Sidebar ─────────────────────────────── */}
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">🌱</span>
          <div>
            <h1 className="brand-name">KrishiMind</h1>
            <p className="brand-sub">Agricultural Intelligence</p>
          </div>
        </div>

        <div className="sidebar-section-label">Agent Pipeline</div>
        <div className="agent-list">
          {AGENTS.map((a, i) => (
            <div
              key={a.name}
              className={`agent-row ${agentIdx === i ? 'active' : ''} ${agentIdx > i ? 'done' : ''}`}
              style={{ '--c': a.color }}
            >
              <span className="agent-avatar">{a.icon}</span>
              <span className="agent-name">{a.name}</span>
              {agentIdx === i && <span className="agent-pulse" />}
            </div>
          ))}
        </div>

        <div className="sidebar-section-label" style={{ marginTop: 'auto' }}>Try asking</div>
        <div className="chip-list">
          {CHIPS.map(c => (
            <button
              key={c.label}
              className="chip"
              onClick={() => send(c.label)}
              disabled={loading}
            >
              <span>{c.icon}</span> {c.label}
            </button>
          ))}
        </div>

        <div className="powered">
          <span className="powered-tag">Google ADK</span>
          <span className="powered-tag">MCP</span>
          <span className="powered-tag">Multi-Agent</span>
        </div>
      </aside>

      {/* ── Chat Area ────────────────────────────── */}
      <main className="chat-area">
        <div className="messages">
          {messages.map((m, i) => (
            <div key={i} className={`msg ${m.role}`}>
              {m.role === 'assistant' && (
                <span className="msg-avatar">🌱</span>
              )}
              <div className="msg-bubble">
                {m.content.split('\n').map((line, j) => (
                  <span key={j}>{line}{j < m.content.split('\n').length - 1 && <br />}</span>
                ))}
              </div>
            </div>
          ))}

          {loading && (
            <div className="msg assistant">
              <span className="msg-avatar">🌱</span>
              <div className="msg-bubble loading-bubble">
                <span className="loading-label">{LOADING_MSGS[msgIdx]}</span>
                <span className="dots"><span/><span/><span/></span>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <div className="input-row">
          <div className={`status-pill ${loading ? 'busy' : 'ready'}`}>
            <span className="status-dot" />
            {loading ? 'Processing' : 'Ready'}
          </div>
          <form className="input-form" onSubmit={e => { e.preventDefault(); send(input) }}>
            <input
              className="input-box"
              value={input}
              onChange={e => setInput(e.target.value)}
              placeholder="Ask about crops, weather, or fertilizers…"
              disabled={loading}
              autoFocus
            />
            <button
              className="send-btn"
              type="submit"
              disabled={loading || !input.trim()}
            >
              Send ↗
            </button>
          </form>
        </div>
      </main>
    </div>
  )
}
