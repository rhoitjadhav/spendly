import { C, card, MONO } from '../lib/theme'
import { BAD, btn, btnPrimary, capStyle, Confidence, OK, Soon, thStyle, WARN } from './ComingSoon'

const CATS = ['Food & dining', 'Shopping', 'Groceries', 'Bills & utilities', 'Travel', 'Entertainment', 'Health']

const SAMPLE = [
  { date: '2 Apr', merchant: 'Swiggy Instamart', cat: 'Shopping', conf: 58, amt: '₹2,030.00' },
  { date: '3 Apr', merchant: 'UPI/98123/PAYMENT', cat: 'Uncategorised', conf: null, amt: '₹450.00' },
  { date: '5 Apr', merchant: 'Amazon', cat: 'Shopping', conf: 96, amt: '₹4,899.00' },
  { date: '9 Apr', merchant: 'Decathlon', cat: 'Shopping', conf: 91, amt: '₹2,999.00' },
  { date: '12 Apr', merchant: 'Blinkit', cat: 'Groceries', conf: 88, amt: '₹845.00' },
]

function CatPill({ cat }: { cat: string }) {
  const none = cat === 'Uncategorised'
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', height: 24, padding: '0 9px', borderRadius: 99, fontSize: 12, whiteSpace: 'nowrap', background: none ? WARN + '1f' : C.inputBg, border: `1px solid ${none ? WARN : C.border}`, color: none ? C.t1 : C.t2 }}>{cat}</span>
  )
}

function FixPanel() {
  return (
    <div style={{ ...card, padding: 18, display: 'flex', flexDirection: 'column', gap: 16, width: 340, flexShrink: 0 }}>
      <div>
        <div style={{ fontSize: 15, fontWeight: 600, color: C.t1 }}>Fix category</div>
        <div style={{ fontSize: 12.5, color: C.t3, marginTop: 3 }}>Swiggy Instamart · ₹2,030.00 on 2 Apr</div>
      </div>
      <div>
        <div style={{ ...capStyle, marginBottom: 8 }}>Category</div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 6 }}>
          {CATS.map(c => {
            const sel = c === 'Groceries'
            return (
              <Soon key={c} aria-pressed={sel} style={{ height: 34, padding: '0 10px', borderRadius: 8, border: `1px solid ${sel ? C.accentBdr : C.border}`, background: sel ? C.accentSub : C.bg, color: sel ? C.t1 : C.t2, fontSize: 12.5, fontFamily: 'inherit', textAlign: 'left', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 6, cursor: 'default' }}>
                <span>{c}</span>{sel && <span style={{ fontSize: 10.5, color: C.accentL, fontWeight: 600 }}>SUGGESTED</span>}
              </Soon>
            )
          })}
        </div>
      </div>
      <label style={{ display: 'flex', gap: 10, alignItems: 'flex-start', fontSize: 13, color: C.t2, lineHeight: 1.5 }}>
        <input type="checkbox" defaultChecked style={{ marginTop: 3, accentColor: 'var(--accent)' }} />
        <span>Apply to all 9 Swiggy Instamart transactions<span style={{ display: 'block', fontSize: 12, color: C.t3 }}>Changes 9 past transactions. Future uploads follow this rule.</span></span>
      </label>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12, fontSize: 13, color: C.t2 }}>
        <span>Remember this rule for future uploads</span>
        <span role="switch" aria-checked="true" aria-label="Remember this rule" style={{ width: 34, height: 20, borderRadius: 99, background: C.accent, position: 'relative', flexShrink: 0 }}>
          <span style={{ position: 'absolute', right: 3, top: 3, width: 14, height: 14, borderRadius: '50%', background: '#fff' }} />
        </span>
      </div>
      <div style={{ borderRadius: 8, background: C.inputBg, border: `1px solid ${C.borderFaint}`, padding: '10px 12px', ...MONO, fontSize: 12, color: C.t2, lineHeight: 1.7 }}>
        <div><span style={{ color: C.t3 }}>Shopping </span><span style={{ color: BAD }}>−₹6,480.00</span></div>
        <div><span style={{ color: C.t3 }}>Groceries </span><span style={{ color: OK }}>+₹6,480.00</span></div>
        <div style={{ fontFamily: "'Inter', sans-serif", fontSize: 11.5, color: C.t3, marginTop: 2 }}>Impact on March totals, shown before you save</div>
      </div>
      <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
        <Soon style={btn}>Cancel</Soon>
        <Soon style={btnPrimary}>Save category</Soon>
      </div>
    </div>
  )
}

export default function ReviewQueuePreview() {
  return (
    <div>
      <div style={{ display: 'flex', gap: 24, alignItems: 'flex-start', flexWrap: 'wrap' }}>
        <div style={{ flex: 1, minWidth: 320 }}>
          <div style={{ ...card, overflow: 'hidden' }}>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
                <thead>
                  <tr>
                    {['Date', 'Merchant', 'Category', 'Amount', 'Confidence'].map((h, i) => <th key={h} scope="col" style={thStyle(i === 3 ? 'right' : 'left')}>{h}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {SAMPLE.map((t, i) => (
                    <tr key={i} style={{ borderTop: i ? `1px solid ${C.borderFaint}` : 'none', background: i === 0 ? C.accentSub : 'transparent' }}>
                      <td style={{ padding: '9px 12px', color: C.t3, whiteSpace: 'nowrap' }}>{t.date}</td>
                      <td style={{ padding: '9px 12px', color: C.t1 }}>{t.merchant}</td>
                      <td style={{ padding: '9px 12px' }}><CatPill cat={t.cat} /></td>
                      <td style={{ padding: '9px 12px', textAlign: 'right', ...MONO, color: C.t1, whiteSpace: 'nowrap' }}>{t.amt}</td>
                      <td style={{ padding: '9px 12px' }}><Confidence value={t.conf} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          <div style={{ marginTop: 12, fontSize: 12.5, color: C.t3 }}>Showing transactions that need a category. Confidence is how sure the categoriser is.</div>
        </div>
        <FixPanel />
      </div>
    </div>
  )
}
