import type { CSSProperties } from 'react'
import { Sparkles } from 'lucide-react'
import { C, MONO } from '../lib/theme'

export const OK = '#4ade80'
export const WARN = '#fbbf24'
export const BAD = '#f87171'

export const capStyle: CSSProperties = { fontSize: 11, fontWeight: 600, letterSpacing: '.06em', textTransform: 'uppercase', color: C.t3 }

export const thStyle = (align: 'left' | 'right' = 'left'): CSSProperties => ({
  textAlign: align, padding: '8px 12px', fontSize: 11, fontWeight: 600, letterSpacing: '.05em',
  textTransform: 'uppercase', color: C.t3, background: C.inputBg, borderBottom: `1px solid ${C.border}`,
})

export const btn: CSSProperties = {
  display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 6, height: 32, padding: '0 12px',
  borderRadius: 8, fontSize: 13, fontWeight: 500, fontFamily: 'inherit', border: `1px solid ${C.border}`,
  background: C.surface, color: C.t1, cursor: 'not-allowed', opacity: 0.55,
}
export const btnPrimary: CSSProperties = { ...btn, border: 'none', background: C.accent, color: '#fff' }
export const btnGhost: CSSProperties = { ...btn, border: 'none', background: 'transparent', color: C.t3 }

export function ComingSoon({ feature }: { feature: string }) {
  return (
    <div role="status" style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', marginBottom: 16, borderRadius: 10, background: C.accentSub, border: `1px solid ${C.accentBdr}`, fontSize: 13, color: C.t2 }}>
      <Sparkles size={15} style={{ color: C.accentL, flexShrink: 0 }} />
      <span><strong style={{ color: C.t1, fontWeight: 600 }}>{feature} is coming soon.</strong> This is a preview with sample data, so nothing here is saved or changed yet.</span>
    </div>
  )
}

export function Confidence({ value }: { value: number | null }) {
  if (value === null) return <span style={{ fontSize: 12, color: C.t3 }}>—</span>
  const color = value >= 90 ? OK : value >= 70 ? WARN : BAD
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: 12, color: C.t2, whiteSpace: 'nowrap' }}>
      <span style={{ width: 6, height: 6, borderRadius: '50%', background: color }} />
      <span style={MONO}>{value}%</span>
    </span>
  )
}

export function Segment({ items, active }: { items: string[]; active: string }) {
  return (
    <div style={{ display: 'inline-flex', padding: 3, borderRadius: 9, background: C.inputBg, border: `1px solid ${C.border}` }}>
      {items.map(it => (
        <span key={it} aria-current={it === active} style={{ height: 26, padding: '0 11px', borderRadius: 7, display: 'inline-flex', alignItems: 'center', background: it === active ? C.surface : 'transparent', color: it === active ? C.t1 : C.t3, fontSize: 12.5, fontWeight: 500 }}>{it}</span>
      ))}
    </div>
  )
}
