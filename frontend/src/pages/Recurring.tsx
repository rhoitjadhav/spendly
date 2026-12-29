import { useState } from 'react'
import HeaderSlot from '../components/HeaderSlot'
import { C, card, MONO } from '../lib/theme'
import { btn, btnGhost, btnPrimary, capStyle, ComingSoon, Confidence, Segment, Soon, thStyle, WARN } from '../components/ComingSoon'

type Status = 'active' | 'review' | 'stopped'

const SAMPLE: { name: string; cat: string; amt: string; cadence: string; next: string; last: string; conf: number; status: Status }[] = [
  { name: 'Airtel Postpaid', cat: 'Bills & utilities', amt: '₹2,359.00', cadence: 'Monthly', next: '2 May', last: '2 Apr', conf: 99, status: 'active' },
  { name: 'ACT Fibernet', cat: 'Bills & utilities', amt: '₹2,124.00', cadence: 'Monthly', next: '27 Apr', last: '27 Mar', conf: 98, status: 'active' },
  { name: 'Netflix', cat: 'Entertainment', amt: '₹649.00', cadence: 'Monthly', next: '28 Apr', last: '28 Mar', conf: 97, status: 'active' },
  { name: 'Spotify', cat: 'Entertainment', amt: '₹119.00', cadence: 'Monthly', next: '2 May', last: '2 Apr', conf: 95, status: 'active' },
  { name: 'BESCOM', cat: 'Bills & utilities', amt: '₹1,860–2,860', cadence: 'Monthly · varies', next: '11 May', last: '11 Apr', conf: 84, status: 'review' },
  { name: 'Cult.fit', cat: 'Health', amt: '₹1,499.00', cadence: 'Monthly', next: '—', last: '3 Feb', conf: 90, status: 'stopped' },
  { name: 'Hotstar', cat: 'Entertainment', amt: '₹299.00', cadence: 'Monthly', next: '—', last: '14 Jan', conf: 88, status: 'stopped' },
]

function Tile({ label, value, sub, tone }: { label: string; value: string; sub: string; tone?: string }) {
  return (
    <div style={{ ...card, padding: '16px 18px', flex: 1, minWidth: 180 }}>
      <div style={capStyle}>{label}</div>
      <div style={{ ...MONO, fontSize: 22, fontWeight: 600, color: tone ?? C.t1, marginTop: 8, letterSpacing: '-0.02em' }}>{value}</div>
      <div style={{ fontSize: 12.5, color: C.t3, marginTop: 4 }}>{sub}</div>
    </div>
  )
}

const VIEWS = ['Active', 'All detected']

export default function Recurring() {
  const [view, setView] = useState('All detected')
  const rows = view === 'Active' ? SAMPLE.filter(r => r.status === 'active') : SAMPLE
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      <HeaderSlot>
        <ComingSoon />
        <Segment items={VIEWS} active={view} onChange={setView} />
      </HeaderSlot>
      <div style={{ display: 'flex', gap: 14, flexWrap: 'wrap' }}>
        <Tile label="Active every month" value="₹5,251.00" sub="4 confirmed subscriptions and bills" />
        <Tile label="Needs review" value="1" sub="Amount changes each month" />
        <Tile label="May have stopped" value="2" sub="₹1,798.00 a month, no recent charge" tone={WARN} />
      </div>
      <div style={{ ...card, overflow: 'hidden' }}>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
            <thead>
              <tr>
                {['Name', 'Cadence', 'Amount', 'Next', 'Last charged', 'Confidence', ''].map((h, i) => (
                  <th key={i} scope="col" style={thStyle(i === 2 || i === 6 ? 'right' : 'left')}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map(r => (
                <tr key={r.name} style={{ borderTop: `1px solid ${C.borderFaint}` }}>
                  <td style={{ padding: '11px 12px', color: C.t1, whiteSpace: 'nowrap' }}>{r.name}<div style={{ fontSize: 12, color: C.t3, marginTop: 2 }}>{r.cat}</div></td>
                  <td style={{ padding: '11px 12px', color: C.t2, whiteSpace: 'nowrap' }}>{r.cadence}</td>
                  <td style={{ padding: '11px 12px', textAlign: 'right', ...MONO, color: C.t1, whiteSpace: 'nowrap' }}>{r.amt}</td>
                  <td style={{ padding: '11px 12px', color: C.t2, whiteSpace: 'nowrap' }}>{r.next}</td>
                  <td style={{ padding: '11px 12px', color: C.t3, whiteSpace: 'nowrap' }}>{r.last}</td>
                  <td style={{ padding: '11px 12px' }}><Confidence value={r.conf} /></td>
                  <td style={{ padding: '11px 12px', textAlign: 'right' }}>
                    {r.status === 'review' ? <Soon style={btnPrimary}>Confirm</Soon>
                      : r.status === 'stopped' ? <Soon style={btn}>Still active?</Soon>
                      : <Soon style={btnGhost}>Not a subscription</Soon>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <div style={{ fontSize: 12.5, color: C.t3 }}>Detected from repeated payments to the same payee. Confirm, dismiss or mark cancelled. Detection never changes past transactions.</div>
    </div>
  )
}
