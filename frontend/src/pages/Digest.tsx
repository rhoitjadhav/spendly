import { ChevronLeft, ChevronRight } from 'lucide-react'
import { C, card, MONO } from '../lib/theme'
import { btn, btnGhost, btnPrimary, capStyle, ComingSoon, OK } from '../components/ComingSoon'

const SAMPLE = {
  week: '20–26 Apr 2026',
  total: '₹6,212.00',
  delta: '−18% vs last week',
  split: [['Food & Dining', 2110], ['Shopping', 1640], ['Transport', 1050], ['Other', 1412]] as [string, number][],
  insights: [
    'Shopping took the biggest share this week, at 26% of spending.',
    'Next week brings four recurring charges, ₹5,251.00 in total.',
    '23 transactions still need a category, so these totals may shift.',
  ],
  lendings: 'Priya Nair has paid back ₹8,000.00 in part. Karan Shah has paid nothing yet.',
}

const PALETTE = ['var(--accent)', '#8b5cf6', '#f97316', '#60a5fa']
const inr = (n: number) => `₹${n.toLocaleString('en-IN')}`

export default function Digest() {
  const d = SAMPLE
  return (
    <div style={{ maxWidth: 820, margin: '0 auto', display: 'flex', flexDirection: 'column', gap: 16 }}>
      <ComingSoon feature="The weekly digest" />
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6 }}>
        <button disabled aria-label="Previous week" style={btnGhost}><ChevronLeft size={14} /></button>
        <span style={{ fontSize: 13, color: C.t2, ...MONO }}>{d.week}</span>
        <button disabled aria-label="Next week" style={btnGhost}><ChevronRight size={14} /></button>
      </div>

      <div style={{ ...card, padding: '22px 24px' }}>
        <div style={capStyle}>Your week in ₹</div>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 12, flexWrap: 'wrap', marginTop: 8 }}>
          <span style={{ ...MONO, fontSize: 30, fontWeight: 600, color: C.t1, letterSpacing: '-0.02em' }}>{d.total}</span>
          <span style={{ ...MONO, fontSize: 13, fontWeight: 600, color: OK }}>▼ {d.delta}</span>
        </div>
        <div style={{ display: 'flex', height: 10, borderRadius: 99, overflow: 'hidden', marginTop: 16, gap: 2 }}>
          {d.split.map(([l, v], i) => <div key={l} title={l} style={{ flex: v, background: PALETTE[i] }} />)}
        </div>
        <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', marginTop: 10, fontSize: 12.5, color: C.t2 }}>
          {d.split.map(([l, v], i) => (
            <span key={l} style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
              <span style={{ width: 8, height: 8, borderRadius: 2, background: PALETTE[i] }} />{l} <span style={{ ...MONO, color: C.t1 }}>{inr(v)}</span>
            </span>
          ))}
        </div>
      </div>

      <div style={{ ...card, padding: '20px 24px' }}>
        <div style={capStyle}>Insights</div>
        <ul style={{ margin: '12px 0 0', padding: 0, listStyle: 'none', display: 'flex', flexDirection: 'column', gap: 10 }}>
          {d.insights.map((t, i) => (
            <li key={i} style={{ display: 'flex', gap: 10, fontSize: 14, color: C.t2, lineHeight: 1.55 }}>
              <span style={{ width: 6, height: 6, borderRadius: '50%', background: C.accent, marginTop: 8, flexShrink: 0 }} /><span>{t}</span>
            </li>
          ))}
        </ul>
      </div>

      <div style={{ ...card, padding: '18px 24px', display: 'flex', alignItems: 'center', gap: 14, flexWrap: 'wrap' }}>
        <div style={{ flex: 1, minWidth: 220, fontSize: 13.5, color: C.t2, lineHeight: 1.5 }}>{d.lendings}</div>
        <button disabled style={btn}>Review 23 transactions</button>
        <button disabled style={btnPrimary}>Ask about this week</button>
      </div>
    </div>
  )
}
