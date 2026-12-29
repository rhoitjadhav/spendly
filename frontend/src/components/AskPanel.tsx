import { useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { C } from '../lib/theme'
import { useChatStore } from '../store/chatStore'
import { ChatSurface } from '../pages/Ask'

// ── Icons ─────────────────────────────────────────────────────

function Icon({ d, size = 16 }: { d: React.ReactNode; size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" style={{ flexShrink: 0, display: 'block' }}>
      {d}
    </svg>
  )
}

function MessageIcon() { return <Icon size={15} d={<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>} /> }
function ExpandIcon() { return <Icon size={15} d={<><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" x2="14" y1="3" y2="10"/><line x1="3" x2="10" y1="21" y2="14"/></>} /> }
function CloseIcon() { return <Icon size={16} d={<><path d="M18 6 6 18"/><path d="m6 6 12 12"/></>} /> }
function NewChatIcon() { return <Icon size={14} d={<><path d="M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.375 2.625a2.121 2.121 0 1 1 3 3L12 15l-4 1 1-4Z"/></>} /> }

// ── Ask header button ─────────────────────────────────────────

export function AskHeaderButton({ open, onClick }: { open: boolean; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      aria-expanded={open}
      aria-controls="ask-panel"
      style={{
        display: 'inline-flex', alignItems: 'center', gap: 7, height: 32, padding: '0 12px',
        borderRadius: 8, border: `1px solid ${open ? 'var(--accent-bdr)' : C.borderFaint}`,
        background: open ? 'var(--accent-sub)' : C.surface,
        color: open ? 'var(--accent-l)' : C.t2,
        fontSize: 13, fontWeight: 500, cursor: 'pointer', fontFamily: 'inherit', transition: 'all .15s',
      }}
    >
      <MessageIcon />
      Ask
    </button>
  )
}

// ── Slide-over panel ──────────────────────────────────────────

interface AskPanelProps {
  open: boolean
  onClose: () => void
}

const iconBtn: React.CSSProperties = {
  width: 32, height: 32, borderRadius: 8, border: 'none',
  background: 'transparent', color: C.t3,
  display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: 'pointer',
}

export default function AskPanel({ open, onClose }: AskPanelProps) {
  const navigate = useNavigate()
  const { reset } = useChatStore()
  const closeRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    if (!open) return
    const handler = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    document.addEventListener('keydown', handler)
    return () => document.removeEventListener('keydown', handler)
  }, [open, onClose])

  if (!open) return null

  return (
    <aside
      id="ask-panel"
      role="dialog"
      aria-label="Ask assistant"
      aria-modal="true"
      style={{
        position: 'absolute', top: 0, right: 0, bottom: 0, width: 420,
        background: C.bg, borderLeft: `1px solid ${C.border}`,
        boxShadow: '0 16px 48px rgba(0,0,0,.18)',
        display: 'flex', flexDirection: 'column', zIndex: 10,
      }}
    >
      <div style={{ height: 56, flexShrink: 0, display: 'flex', alignItems: 'center', gap: 4, padding: '0 10px 0 16px', background: C.nav, borderBottom: `1px solid var(--border-faint)` }}>
        <span style={{ color: 'var(--accent-l)', display: 'flex', marginRight: 6 }}><MessageIcon /></span>
        <h2 style={{ margin: 0, fontSize: 14, fontWeight: 600, color: C.t1 }}>Ask</h2>
        <div style={{ marginLeft: 'auto', display: 'flex', gap: 2 }}>
          <button onClick={reset} aria-label="New chat" title="New chat" style={iconBtn}><NewChatIcon /></button>
          <button onClick={() => { navigate('/ask'); onClose() }} aria-label="Open full page" title="Open full page" style={iconBtn}><ExpandIcon /></button>
          <button ref={closeRef} onClick={onClose} aria-label="Close" title="Close (Esc)" style={iconBtn}><CloseIcon /></button>
        </div>
      </div>

      <ChatSurface compact={true} />
    </aside>
  )
}
