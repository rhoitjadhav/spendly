import type { CSSProperties } from 'react'
import { C } from '../lib/theme'
import { MONO } from '../lib/theme'

export const OK = '#4ade80'
export const WARN = '#fbbf24'
export const BAD = '#f87171'

export const capStyle: CSSProperties = { fontSize: 11, fontWeight: 600, letterSpacing: '.06em', textTransform: 'uppercase', color: C.t3 }

export const thStyle = (align: 'left' | 'right' = 'left'): CSSProperties => ({
  textAlign: align, padding: '8px 12px', fontSize: 11, fontWeight: 600, letterSpacing: '.05em',
  textTransform: 'uppercase', color: C.t3, background: C.inputBg, borderBottom: `1px solid ${C.border}`,
})

const COMING_SOON = 'Coming soon'

export const btn: CSSProperties = {
  display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 6, height: 32, padding: '0 12px',
  borderRadius: 8, fontSize: 13, fontWeight: 500, fontFamily: 'inherit', border: `1px solid ${C.border}`,
  background: C.surface, color: C.t1, cursor: 'default',
}
export const btnPrimary: CSSProperties = { ...btn, border: 'none', background: C.accent, color: '#fff' }
export const btnGhost: CSSProperties = { ...btn, border: 'none', background: 'transparent', color: C.t3 }

// Buttons in the previews look like the design but do nothing yet.
export function Soon({ style, children, ...rest }: React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button type="button" title={COMING_SOON} aria-disabled="true" onClick={e => e.preventDefault()} style={style} {...rest}>{children}</button>
}

export function ComingSoon() {
  return (
    <span role="status" style={{ display: 'inline-flex', alignItems: 'center', height: 24, padding: '0 9px', borderRadius: 99, background: C.accentSub, border: `1px solid ${C.accentBdr}`, color: C.accentL, fontSize: 11.5, fontWeight: 600, letterSpacing: '.02em', whiteSpace: 'nowrap' }}>
      {COMING_SOON} · sample data
    </span>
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

export function Segment({ items, active, onChange }: { items: string[]; active: string; onChange?: (item: string) => void }) {
  return (
    <div role="tablist" style={{ display: 'inline-flex', padding: 3, borderRadius: 9, background: C.inputBg, border: `1px solid ${C.border}` }}>
      {items.map(it => (
        <button key={it} role="tab" aria-selected={it === active} onClick={() => onChange?.(it)} style={{ height: 26, padding: '0 11px', borderRadius: 7, border: 'none', background: it === active ? C.surface : 'transparent', color: it === active ? C.t1 : C.t3, fontSize: 12.5, fontWeight: 500, cursor: 'pointer', fontFamily: 'inherit' }}>{it}</button>
      ))}
    </div>
  )
}
