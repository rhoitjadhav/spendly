import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { C, MONO } from '../lib/theme'
import { useChatStore } from '../store/chatStore'
import type { AssistantMessage, Message, UserMessage } from '../store/chatStore'
import type { ChartData, ToolCall } from '../api/ask'
import { sendMessage } from '../api/ask'

// ── Constants ─────────────────────────────────────────────────

const SUGGESTIONS = [
  'How much did I spend last month?',
  'Compare my food spending this month vs last month',
  'What are my top 5 merchants this year?',
  'Who still owes me money?',
]

const STATUS_COLORS: Record<string, string> = {
  settled: '#4ade80',
  partial: '#fbbf24',
  outstanding: '#f87171',
}

let _id = 0
const uid = () => `m${Date.now()}${++_id}`
const now = () =>
  new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: false })

// ── Markdown renderer ─────────────────────────────────────────

const NUM_RE = /([−\-+]?₹[\d,]+(?:\.\d+)?|[−\-+]?\d+(?:\.\d+)?%)/g

function renderNums(text: string) {
  return text.split(NUM_RE).map((s, i) =>
    i % 2 ? (
      <span key={i} style={{ ...MONO, fontSize: '0.94em', fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' }}>
        {s}
      </span>
    ) : (
      s
    )
  )
}

function renderInline(text: string, key = '') {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((seg, i) => {
    if (!seg) return null
    if (seg.startsWith('**'))
      return (
        <strong key={key + i} style={{ fontWeight: 600, color: C.t1 }}>
          {renderNums(seg.slice(2, -2))}
        </strong>
      )
    if (seg.startsWith('`'))
      return (
        <code key={key + i} style={{ ...MONO, fontSize: '0.92em', background: 'var(--input-bg)', border: `1px solid var(--border-faint)`, borderRadius: 4, padding: '1px 5px' }}>
          {seg.slice(1, -1)}
        </code>
      )
    return <span key={key + i}>{renderNums(seg)}</span>
  })
}

function isNumCell(s: string) {
  const raw = s.trim().replace(/^\*\*|\*\*$/g, '')
  return /^[−\-+]?(₹[\d,]+(\.\d+)?|\d[\d,]*(\.\d+)?%?)$/.test(raw)
}

function StatusPill({ s }: { s: string }) {
  const c = STATUS_COLORS[s.toLowerCase()]
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '2px 8px 2px 7px', borderRadius: 99, background: c + '1f', fontSize: 12, fontWeight: 500, color: C.t1, whiteSpace: 'nowrap' }}>
      <span style={{ width: 6, height: 6, borderRadius: '50%', background: c }} />
      {s}
    </span>
  )
}

type MdBlock =
  | { t: 'lead'; text: string }
  | { t: 'p'; text: string }
  | { t: 'list'; ordered: boolean; items: string[] }
  | { t: 'table'; rows: string[][] }

function parseBlocks(text: string): MdBlock[] {
  const lines = text.split('\n')
  const blocks: MdBlock[] = []
  let i = 0
  while (i < lines.length) {
    const l = lines[i]
    if (!l.trim()) { i++; continue }

    if (blocks.length === 0 && /^\*\*[^*]+\*\*$/.test(l.trim())) {
      blocks.push({ t: 'lead', text: l.trim() })
      i++
      continue
    }

    if (l.trim().startsWith('|')) {
      const rows: string[][] = []
      while (i < lines.length && lines[i].trim().startsWith('|')) {
        if (!/^\|[\s\-:|]+\|$/.test(lines[i].trim()))
          rows.push(lines[i].trim().slice(1, -1).split('|').map((c) => c.trim()))
        i++
      }
      blocks.push({ t: 'table', rows })
      continue
    }

    if (/^(\d+\.|-)\s/.test(l.trim())) {
      const ordered = /^\d+\./.test(l.trim())
      const items: string[] = []
      while (i < lines.length && /^(\d+\.|-)\s/.test(lines[i].trim())) {
        items.push(lines[i].trim().replace(/^(\d+\.|-)\s/, ''))
        i++
      }
      blocks.push({ t: 'list', ordered, items })
      continue
    }

    const para: string[] = []
    while (i < lines.length && lines[i].trim() && !lines[i].trim().startsWith('|') && !/^(\d+\.|-)\s/.test(lines[i].trim())) {
      para.push(lines[i].trim())
      i++
    }
    blocks.push({ t: 'p', text: para.join(' ') })
  }
  return blocks
}

function MdTable({ rows }: { rows: string[][] }) {
  const [head, ...body] = rows
  if (!head) return null
  const numCols = head.map((_, ci) => body.length > 0 && body.every((r) => isNumCell(r[ci] || '') || !(r[ci] || '').trim()))
  return (
    <div style={{ border: `1px solid ${C.border}`, borderRadius: 8, overflow: 'hidden' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
        <thead>
          <tr>
            {head.map((h, ci) => (
              <th key={ci} scope="col" style={{ textAlign: numCols[ci] ? 'right' : 'left', padding: '7px 12px', fontSize: 11, fontWeight: 600, letterSpacing: '.05em', textTransform: 'uppercase', color: C.t3, background: 'var(--input-bg)', borderBottom: `1px solid ${C.border}` }}>
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {body.map((r, ri) => {
            const total = /^\*\*/.test(r[0])
            return (
              <tr key={ri} style={{ borderTop: ri ? `1px solid var(--border-faint)` : 'none', background: total ? C.hover : 'transparent' }}>
                {r.map((c, ci) => (
                  <td key={ci} style={{ padding: '7px 12px', textAlign: numCols[ci] ? 'right' : 'left', color: numCols[ci] ? C.t1 : C.t2, whiteSpace: numCols[ci] ? 'nowrap' : 'normal' }}>
                    {STATUS_COLORS[c.toLowerCase()] ? <StatusPill s={c} /> : renderInline(c, `${ri}-${ci}`)}
                  </td>
                ))}
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function AskMarkdown({ text, compact = false }: { text: string; compact?: boolean }) {
  const blocks = parseBlocks(text)
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: compact ? 10 : 12, fontSize: 14, lineHeight: 1.6, color: C.t2 }}>
      {blocks.map((b, bi) => {
        if (b.t === 'lead')
          return (
            <div key={bi} style={{ ...MONO, fontSize: compact ? 22 : 26, fontWeight: 600, letterSpacing: '-0.02em', color: C.t1, lineHeight: 1.2, fontVariantNumeric: 'tabular-nums' }}>
              {b.text.slice(2, -2)}
            </div>
          )
        if (b.t === 'p')
          return <p key={bi} style={{ margin: 0 }}>{renderInline(b.text, String(bi))}</p>
        if (b.t === 'list') {
          const Tag = b.ordered ? 'ol' : 'ul'
          return (
            <Tag key={bi} style={{ margin: 0, paddingLeft: b.ordered ? 22 : 12, display: 'flex', flexDirection: 'column', gap: 4 }}>
              {b.items.map((it, ii) => <li key={ii} style={{ paddingLeft: 2 }}>{renderInline(it, `${bi}-${ii}`)}</li>)}
            </Tag>
          )
        }
        if (b.t === 'table') return <MdTable key={bi} rows={b.rows} />
        return null
      })}
    </div>
  )
}

// ── Trace (how I got this) ────────────────────────────────────

function Trace({ calls, open, id }: { calls: ToolCall[]; open: boolean; id: string }) {
  if (!open) return null
  return (
    <div id={id} style={{ display: 'flex', flexDirection: 'column', gap: 8, marginTop: 8 }}>
      {calls.map((c, i) => (
        <div key={i} style={{ border: `1px solid ${C.border}`, borderRadius: 8, background: 'var(--input-bg)', padding: '9px 11px', display: 'flex', flexDirection: 'column', gap: 7 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, ...MONO, fontSize: 12 }}>
            <span style={{ color: C.t3 }}>{i + 1}</span>
            <span style={{ color: C.t1, fontWeight: 600 }}>{c.name}</span>
            {c.error && (
              <span style={{ marginLeft: 'auto', display: 'inline-flex', alignItems: 'center', gap: 5, fontFamily: 'inherit', fontSize: 11.5, fontWeight: 500, color: C.t2, background: '#fbbf2420', borderRadius: 99, padding: '2px 8px' }}>
                <WarnIcon size={12} color="#fbbf24" /> Failed
              </span>
            )}
          </div>
          {c.name === 'run_sql' && typeof (c.arguments as { query?: string }).query === 'string' ? (
            <pre style={{ margin: 0, ...MONO, fontSize: 11.5, lineHeight: 1.6, color: C.t2, whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' as const, background: C.surface, border: `1px solid var(--border-faint)`, borderRadius: 6, padding: '8px 10px' }}>
              {(c.arguments as { query: string }).query}
            </pre>
          ) : (
            <div style={{ ...MONO, fontSize: 11.5, lineHeight: 1.7, color: C.t2 }}>
              {Object.entries(c.arguments).map(([k, v]) => (
                <div key={k}><span style={{ color: C.t3 }}>{k}: </span>{JSON.stringify(v)}</div>
              ))}
            </div>
          )}
          {c.error && <div style={{ ...MONO, fontSize: 11.5, color: C.t2 }}><span style={{ color: C.t3 }}>error: </span>{c.error}</div>}
        </div>
      ))}
    </div>
  )
}

// ── Minimal SVG icons ─────────────────────────────────────────

function Icon({ d, size = 16, strokeWidth = 2, color }: { d: React.ReactNode; size?: number; strokeWidth?: number; color?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color || 'currentColor'} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" style={{ flexShrink: 0, display: 'block' }}>
      {d}
    </svg>
  )
}

function WarnIcon({ size = 16, color }: { size?: number; color?: string }) {
  return <Icon size={size} color={color} d={<><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/></>} />
}
function ChevronIcon() {
  return <Icon d={<path d="m9 18 6-6-6-6"/>} size={13} strokeWidth={2} />
}
function SendIcon() { return <Icon d={<><path d="m5 12 7-7 7 7"/><path d="M12 19V5"/></>} size={16} strokeWidth={2.2} /> }
function CopyIcon() { return <Icon size={13} d={<><rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></>} /> }
function CheckIcon() { return <Icon size={13} d={<path d="M20 6 9 17l-5-5"/>} /> }
function RetryIcon() { return <Icon size={14} d={<><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></>} /> }
function DownIcon() { return <Icon size={14} d={<><path d="M12 5v14"/><path d="m19 12-7 7-7-7"/></>} /> }

function InfoIcon({ size = 13 }: { size?: number }) { return <Icon size={size} d={<><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></>} /> }
function SearchXIcon() { return <Icon size={13} d={<><path d="m13.5 8.5-5 5"/><path d="m8.5 8.5 5 5"/><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></>} /> }
function AskIcon({ size = 18 }: { size?: number }) {
  return <Icon size={size} d={<><path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/></>} />
}
function UploadIcon({ size = 14 }: { size?: number }) {
  return <Icon size={size} d={<><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></>} />
}

// ── Message components ────────────────────────────────────────

const ghostBtn: React.CSSProperties = { display: 'inline-flex', alignItems: 'center', gap: 6, height: 28, padding: '0 8px', borderRadius: 7, border: 'none', background: 'transparent', color: C.t3, fontSize: 12.5, fontWeight: 500, cursor: 'pointer', fontFamily: 'inherit' }

// ── Charts (Variant C: one chart, sits under the headline) ───

const CHART_COLORS = ['#6366f1', '#8b5cf6', '#22d3ee', '#f59e0b', '#4ade80', '#f87171', '#94a3b8']
const CAP: React.CSSProperties = { fontSize: 11, fontWeight: 600, letterSpacing: '.06em', textTransform: 'uppercase', color: C.t3 }

function fmtAmt(v: number, unit: string) {
  if (unit === '%') return `${v.toFixed(1)}%`
  if (!unit) return v.toLocaleString('en-IN', { maximumFractionDigits: 2 })
  return `${v < 0 ? '−' : ''}${unit}${Math.abs(v).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

function fmtTick(v: number, unit: string) {
  if (unit === '%' || !unit) return fmtAmt(v, unit)
  if (Math.abs(v) >= 1e5) return `${unit}${(v / 1e5).toFixed(1)}L`
  if (Math.abs(v) >= 1e3) return `${unit}${(v / 1e3).toFixed(0)}k`
  return `${unit}${Math.round(v)}`
}

function DonutChart({ chart }: { chart: ChartData }) {
  const { labels, values, unit } = chart
  const total = values.reduce((s, v) => s + v, 0)
  const circ = 2 * Math.PI * 50
  let acc = 0
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 20, flexWrap: 'wrap' }}>
      <svg width="150" height="150" viewBox="0 0 120 120" role="img" aria-label={`Donut chart, total ${fmtAmt(total, unit)}`} style={{ flexShrink: 0 }}>
        <circle cx="60" cy="60" r="50" fill="none" style={{ stroke: 'var(--border-faint)' }} strokeWidth="16" />
        {values.map((v, i) => {
          const f = total ? v / total : 0
          const seg = (
            <circle key={labels[i]} cx="60" cy="60" r="50" fill="none" style={{ stroke: CHART_COLORS[i % CHART_COLORS.length] }} strokeWidth="16" strokeDasharray={`${f * circ} ${circ}`} strokeDashoffset={-acc * circ} transform="rotate(-90 60 60)" />
          )
          acc += f
          return seg
        })}
        <text x="60" y="64" textAnchor="middle" style={{ fill: 'var(--t1)', ...MONO, fontSize: 11, fontWeight: 600 }}>{fmtAmt(total, unit)}</text>
      </svg>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 6, flex: 1, minWidth: 200 }}>
        {labels.map((l, i) => (
          <div key={l} style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13 }}>
            <span style={{ width: 8, height: 8, borderRadius: 2, background: CHART_COLORS[i % CHART_COLORS.length], flexShrink: 0 }} />
            <span style={{ color: C.t2, flex: 1 }}>{l}</span>
            <span style={{ ...MONO, color: C.t1 }}>{fmtAmt(values[i] ?? 0, unit)}</span>
            <span style={{ ...MONO, color: C.t3, width: 48, textAlign: 'right' }}>{total ? ((values[i] ?? 0) / total * 100).toFixed(1) : '0.0'}%</span>
          </div>
        ))}
      </div>
    </div>
  )
}

function HBarChart({ chart }: { chart: ChartData }) {
  const { labels, values, unit } = chart
  const max = Math.max(...values, 1)
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      {labels.map((l, i) => (
        <div key={l} style={{ display: 'grid', gridTemplateColumns: '110px 1fr auto', gap: 10, alignItems: 'center', fontSize: 13 }}>
          <span style={{ color: C.t2, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{l}</span>
          <div style={{ height: 10, background: 'var(--border-faint)', borderRadius: 99, overflow: 'hidden' }}>
            <div style={{ width: `${(values[i] ?? 0) / max * 100}%`, height: '100%', background: CHART_COLORS[0], borderRadius: 99 }} />
          </div>
          <span style={{ ...MONO, color: C.t1, whiteSpace: 'nowrap' }}>{fmtAmt(values[i] ?? 0, unit)}</span>
        </div>
      ))}
    </div>
  )
}

function ColumnChart({ chart }: { chart: ChartData }) {
  const { labels, values, unit } = chart
  const max = Math.max(...values, 1)
  return (
    <div style={{ display: 'flex', alignItems: 'flex-end', gap: 14, height: 190 }}>
      {labels.map((l, i) => (
        <div key={l} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-end', height: '100%', gap: 6, minWidth: 0 }}>
          <span style={{ ...MONO, fontSize: 12, color: C.t1, whiteSpace: 'nowrap' }}>{fmtAmt(values[i] ?? 0, unit)}</span>
          <div style={{ width: '100%', maxWidth: 64, height: (values[i] ?? 0) / max * 130, borderRadius: '4px 4px 0 0', background: CHART_COLORS[0] }} />
          <span style={{ fontSize: 12, color: C.t3, textAlign: 'center' }}>{l}</span>
        </div>
      ))}
    </div>
  )
}

function TrendChart({ chart, area }: { chart: ChartData; area: boolean }) {
  const { labels, values, unit, title } = chart
  const data = labels.map((label, i) => ({ label, value: values[i] ?? 0 }))
  return (
    <ResponsiveContainer width="100%" height={180}>
      <AreaChart data={data} margin={{ left: 0, right: 8, top: 8, bottom: 0 }}>
        <defs>
          <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#6366f1" stopOpacity={0.18} />
            <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid vertical={false} stroke="var(--border-faint)" />
        <XAxis dataKey="label" tick={{ fontSize: 11, fill: 'var(--t3)' }} axisLine={false} tickLine={false} />
        <YAxis tick={{ fontSize: 11, fill: 'var(--t3)' }} tickFormatter={(v: number) => fmtTick(v, unit)} axisLine={false} tickLine={false} width={52} />
        <Tooltip formatter={(v: number) => [fmtAmt(v, unit), title]} contentStyle={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 8, fontSize: 13 }} />
        <Area type="monotone" dataKey="value" stroke="#818cf8" strokeWidth={2} fill={area ? 'url(#areaGrad)' : 'none'} dot={{ r: 3.5, fill: '#818cf8', strokeWidth: 0 }} activeDot={{ r: 5 }} />
      </AreaChart>
    </ResponsiveContainer>
  )
}

function AskChart({ chart }: { chart: ChartData }) {
  switch (chart.type) {
    case 'donut': return <DonutChart chart={chart} />
    case 'bar': return <HBarChart chart={chart} />
    case 'column': return <ColumnChart chart={chart} />
    case 'line': return <TrendChart chart={chart} area={false} />
    case 'area': return <TrendChart chart={chart} area />
    default: return null
  }
}

// ── Chart-led answer card (Variant C) ─────────────────────────

function Insights({ items }: { items: string[] }) {
  return (
    <div style={{ borderTop: '1px solid var(--border-faint)', paddingTop: 12, display: 'flex', flexDirection: 'column', gap: 8 }}>
      <div style={CAP}>Insights</div>
      <ul style={{ margin: 0, padding: 0, listStyle: 'none', display: 'flex', flexDirection: 'column', gap: 7 }}>
        {items.map((t, i) => (
          <li key={i} style={{ display: 'flex', gap: 9, fontSize: 13.5, color: C.t2, lineHeight: 1.5 }}>
            <span style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--accent)', marginTop: 7, flexShrink: 0 }} />
            <span>{renderInline(t, `ins${i}`)}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}

function ChartAnswer({ text, charts, insights: given, compact }: { text: string; charts: ChartData[]; insights: string[]; compact: boolean }) {
  const [open, setOpen] = useState(false)
  const blocks = parseBlocks(text)
  const lead = blocks.find((b) => b.t === 'lead')
  const paras = blocks.filter((b): b is Extract<MdBlock, { t: 'p' }> => b.t === 'p')
  const tables = blocks.filter((b): b is Extract<MdBlock, { t: 'table' }> => b.t === 'table')
  // Structured insights win; bullets in the answer are only a fallback.
  const insights = given.length ? given : blocks.flatMap((b) => (b.t === 'list' ? b.items : []))

  // With a headline figure, a short first paragraph is its label; the rest is the caption.
  const label = lead && paras[0] && paras[0].text.length <= 90 ? paras[0] : undefined
  const caption = paras.filter((p) => p !== label)
  const chart = charts[0]

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
      {(chart || lead) && (
        <div>
          {chart && <div style={{ ...CAP, marginBottom: 6 }}>{chart.title}</div>}
          {lead && (
            <div style={{ ...MONO, fontSize: compact ? 22 : 26, fontWeight: 600, color: C.t1, letterSpacing: '-0.02em', lineHeight: 1.2, fontVariantNumeric: 'tabular-nums' }}>
              {lead.text.slice(2, -2)}
            </div>
          )}
          {label && <div style={{ fontSize: 13, color: C.t3, marginTop: 2 }}>{renderInline(label.text, 'label')}</div>}
        </div>
      )}
      {charts.map((c, i) => <AskChart key={i} chart={c} />)}
      {caption.map((p, i) => (
        <p key={i} style={{ margin: 0, fontSize: 13.5, color: C.t2, lineHeight: 1.55 }}>{renderInline(p.text, `cap${i}`)}</p>
      ))}
      {tables.length > 0 && (
        <div>
          <button className="ask-btn" onClick={() => setOpen((o) => !o)} aria-expanded={open} style={ghostBtn}>
            <span style={{ display: 'inline-flex', transform: open ? 'rotate(90deg)' : 'none', transition: 'transform .15s' }}><ChevronIcon /></span>
            Details
          </button>
          {open && (
            <div style={{ marginTop: 8, display: 'flex', flexDirection: 'column', gap: 10 }}>
              {tables.map((t, i) => <MdTable key={i} rows={t.rows} />)}
            </div>
          )}
        </div>
      )}
      {insights.length > 0 && <Insights items={insights} />}
    </div>
  )
}

function UserMsg({ m, compact }: { m: UserMessage; compact?: boolean }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
      <div style={{ maxWidth: compact ? '86%' : '72%', background: 'var(--accent-sub)', border: `1px solid var(--accent-bdr)`, borderRadius: '12px 12px 4px 12px', padding: '9px 13px', fontSize: 14, lineHeight: 1.55, color: C.t1, whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' as const }}>
        {m.content}
      </div>
    </div>
  )
}

function ThinkingMsg({ m }: { m: AssistantMessage }) {
  const [t, setT] = useState(0)
  useEffect(() => {
    const iv = setInterval(() => setT(Math.floor((Date.now() - (m.startedAt ?? Date.now())) / 1000)), 500)
    return () => clearInterval(iv)
  }, [m.startedAt])
  return (
    <div role="status" aria-label="Assistant is working on an answer" style={{ display: 'inline-flex', alignItems: 'center', gap: 10, height: 44, padding: '0 14px', background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, width: 'fit-content' }}>
      <span className="ask-dots" aria-hidden="true"><i /><i /><i /></span>
      <span style={{ fontSize: 13, color: C.t3 }}>{t >= 6 ? 'Still working — bigger questions take a little longer' : 'Looking through your data'}</span>
      <span style={{ ...MONO, fontSize: 12, color: C.t3 }}>{t}s</span>
    </div>
  )
}

function ErrorMsg({ m, onRetry }: { m: AssistantMessage; onRetry: (id: string) => void }) {
  return (
    <div role="alert" style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: '14px 16px', display: 'flex', gap: 12, alignItems: 'flex-start' }}>
      <WarnIcon size={16} color="#f87171" />
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ fontSize: 14, fontWeight: 600, color: C.t1 }}>The assistant is temporarily unavailable</div>
        <div style={{ fontSize: 13, color: C.t3, marginTop: 2, lineHeight: 1.5 }}>Your question is still here. Try again in a moment.</div>
      </div>
      <button onClick={() => onRetry(m.id)} style={{ ...ghostBtn, height: 30, padding: '0 12px', border: `1px solid ${C.border}`, color: C.t1, background: C.surface }}>
        <RetryIcon /> Retry
      </button>
    </div>
  )
}

function AsstMsg({ m, compact, onRetry, onSuggest }: { m: AssistantMessage; compact?: boolean; onRetry: (id: string) => void; onSuggest: (s: string) => void }) {
  const [traceOpen, setTraceOpen] = useState(false)
  const [copied, setCopied] = useState(false)

  if (m.status === 'thinking') return <ThinkingMsg m={m} />
  if (m.status === 'error') return <ErrorMsg m={m} onRetry={onRetry} />

  const calls = m.tool_calls ?? []
  const failed = calls.filter((c) => c.error).length
  const copy = () => {
    navigator.clipboard?.writeText((m.answer ?? '').replace(/\*\*/g, '')).catch(() => {})
    setCopied(true)
    setTimeout(() => setCopied(false), 1600)
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
      <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: compact ? '13px 14px' : '16px 18px' }}>
        {(m.refusal || m.nodata) && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 7, fontSize: 12, fontWeight: 600, color: C.t3, letterSpacing: '.04em', textTransform: 'uppercase', marginBottom: 8 }}>
            {m.refusal ? <InfoIcon /> : <SearchXIcon />}
            {m.refusal ? 'Outside what I can answer' : 'No matching data'}
          </div>
        )}
        {m.refusal || m.nodata
          ? <AskMarkdown text={m.answer ?? ''} compact={compact} />
          : <ChartAnswer text={m.answer ?? ''} charts={m.charts ?? []} insights={m.insights ?? []} compact={!!compact} />}
        {m.refusal && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginTop: 12 }}>
            {SUGGESTIONS.slice(0, 2).map((s) => (
              <button key={s} className="ask-chip" onClick={() => onSuggest(s)} style={{ height: 30, padding: '0 11px', borderRadius: 99, border: `1px solid ${C.border}`, background: C.bg, color: C.t2, fontSize: 12.5, cursor: 'pointer', fontFamily: 'inherit' }}>
                {s}
              </button>
            ))}
          </div>
        )}
        {m.nodata && (
          <div style={{ marginTop: 12 }}>
            <button onClick={() => window.location.assign('/documents')} style={{ ...ghostBtn, height: 30, padding: '0 11px', border: `1px solid ${C.border}`, color: C.t1 }}>
              <UploadIcon /> Upload a statement
            </button>
          </div>
        )}
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 2, paddingLeft: 4, flexWrap: 'wrap' as const }}>
        {m.time && <span style={{ ...MONO, fontSize: 12, color: C.t3, marginRight: 6 }}>{m.time}</span>}
        <button onClick={copy} aria-label="Copy answer" style={ghostBtn}>
          {copied ? <CheckIcon /> : <CopyIcon />} {copied ? 'Copied' : 'Copy'}
        </button>
        {calls.length > 0 && (
          <button onClick={() => setTraceOpen((o) => !o)} aria-expanded={traceOpen} aria-controls={m.id + '-trace'} style={ghostBtn}>
            <span style={{ display: 'inline-flex', transform: traceOpen ? 'rotate(90deg)' : 'none', transition: 'transform .15s' }}><ChevronIcon /></span>
            How I got this
            <span style={{ color: C.t3, fontWeight: 400 }}>· {calls.length} {calls.length === 1 ? 'query' : 'queries'}</span>
            {failed > 0 && <span role="img" aria-label={`${failed} query failed`} style={{ color: '#fbbf24', display: 'inline-flex', marginLeft: 2 }}><WarnIcon size={13} /></span>}
          </button>
        )}
      </div>
      <Trace calls={calls} open={traceOpen} id={m.id + '-trace'} />
    </div>
  )
}

// ── Empty state ───────────────────────────────────────────────

function EmptyState({ onPick, compact = false }: { onPick: (s: string) => void; compact?: boolean }) {
  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'safe center', alignItems: 'center', overflowY: 'auto', padding: compact ? '24px 16px' : '40px 24px', gap: compact ? 18 : 22, minHeight: 0 }}>
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', gap: 10, maxWidth: 520 }}>
        <div style={{ width: 40, height: 40, borderRadius: 10, background: 'var(--accent-sub)', color: 'var(--accent-l)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <AskIcon size={18} />
        </div>
        <h2 style={{ margin: 0, fontSize: compact ? 18 : 20, fontWeight: 700, letterSpacing: '-0.3px', color: C.t1 }}>Ask about your spending and lendings</h2>
        <p style={{ margin: 0, fontSize: 14, color: C.t3, lineHeight: 1.55 }}>Answers are calculated from your uploaded statements and the lendings you've recorded.</p>
      </div>
      <div role="list" style={{ display: 'grid', gridTemplateColumns: compact ? '1fr' : 'repeat(2,minmax(0,1fr))', gap: 8, width: '100%', maxWidth: 620 }}>
        {SUGGESTIONS.map((s) => (
          <button role="listitem" key={s} className="ask-card" onClick={() => onPick(s)} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10, padding: '12px 14px', borderRadius: 10, border: `1px solid ${C.border}`, background: C.surface, color: C.t2, fontSize: 13.5, textAlign: 'left', cursor: 'pointer', fontFamily: 'inherit', lineHeight: 1.4 }}>
            {s}
            <span style={{ color: C.t4, flexShrink: 0, display: 'flex' }}><ChevronIcon /></span>
          </button>
        ))}
      </div>
      <div style={{ display: 'flex', alignItems: 'flex-start', gap: 7, fontSize: 12.5, color: C.t3, lineHeight: 1.5, maxWidth: 620, textAlign: 'left' }}>
        <InfoIcon size={13} /><span>Covers transactions, spending and lendings. Income, savings, balances and budgets aren't tracked.</span>
      </div>
    </div>
  )
}

// ── Composer ──────────────────────────────────────────────────

function Composer({ onSend, disabled, compact = false }: { onSend: (text: string) => void; disabled: boolean; compact?: boolean }) {
  const [v, setV] = useState('')
  const ref = useRef<HTMLTextAreaElement>(null)

  useLayoutEffect(() => {
    const el = ref.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 6 * 21 + 4) + 'px'
  }, [v])

  const submit = () => {
    if (disabled || !v.trim()) return
    onSend(v)
    setV('')
  }

  const n = v.length
  const near = n >= 900
  const at = n >= 1000
  const can = !disabled && v.trim().length > 0

  return (
    <div style={{ padding: compact ? '10px 14px 14px' : '12px 24px 18px' }}>
      <div className="ask-composer" style={{ maxWidth: compact ? 'none' : 760, margin: '0 auto', background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: '8px 8px 8px 14px', display: 'flex', alignItems: 'flex-end', gap: 8, opacity: disabled ? 0.72 : 1, transition: 'border-color .15s, box-shadow .15s' }}>
        <label htmlFor={`composer-${compact ? 'panel' : 'page'}`} style={{ position: 'absolute', width: 1, height: 1, overflow: 'hidden', clip: 'rect(0 0 0 0)' }}>
          Ask a question
        </label>
        <textarea
          id={`composer-${compact ? 'panel' : 'page'}`}
          ref={ref}
          rows={1}
          value={v}
          maxLength={1000}
          disabled={disabled}
          onChange={(e) => setV(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submit() } }}
          placeholder={disabled ? 'Waiting for the answer…' : 'Ask about your spending or lendings'}
          style={{ flex: 1, resize: 'none', border: 'none', outline: 'none', background: 'transparent', color: C.t1, fontFamily: 'inherit', fontSize: 14, lineHeight: '21px', padding: '5px 0', minHeight: 31, maxHeight: 130, cursor: disabled ? 'not-allowed' : 'text' }}
        />
        <button onClick={submit} disabled={!can} aria-label="Send" style={{ width: 32, height: 32, borderRadius: 8, border: 'none', flexShrink: 0, background: can ? 'var(--accent)' : C.hover, color: can ? '#fff' : C.t4, display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: can ? 'pointer' : 'not-allowed', transition: 'background .15s' }}>
          {disabled ? <span className="ask-spin" aria-hidden="true" /> : <SendIcon />}
        </button>
      </div>
      <div style={{ maxWidth: compact ? 'none' : 760, margin: '6px auto 0', display: 'flex', justifyContent: 'space-between', gap: 12, fontSize: 12, color: C.t3, padding: '0 4px', minHeight: near ? 16 : 0 }}>
        <span>
          {disabled
            ? 'You can type again once this answer arrives'
            : <><kbd className="ask-kbd">Enter</kbd> to send · <kbd className="ask-kbd">Shift</kbd> + <kbd className="ask-kbd">Enter</kbd> for a new line</>}
        </span>
        {near && (
          <span aria-live="polite" style={{ ...MONO, marginLeft: 'auto', color: at ? '#f87171' : C.t3, fontWeight: at ? 600 : 400 }}>
            {at ? 'Limit reached · ' : ''}{n.toLocaleString('en-IN')} / 1,000
          </span>
        )}
      </div>
    </div>
  )
}

// ── Message list + surface ────────────────────────────────────

function MessageList({ messages, compact, onRetry, onSuggest }: {
  messages: Message[]
  compact: boolean
  onRetry: (id: string) => void
  onSuggest: (s: string) => void
}) {
  return (
    <div style={{ maxWidth: compact ? 'none' : 760, margin: '0 auto', padding: compact ? '16px 14px 8px' : '28px 24px 12px', display: 'flex', flexDirection: 'column', gap: compact ? 16 : 20 }}>
      {messages.map((m) =>
        m.role === 'user'
          ? <UserMsg key={m.id} m={m} compact={compact} />
          : <AsstMsg key={m.id} m={m as AssistantMessage} compact={compact} onRetry={onRetry} onSuggest={onSuggest} />
      )}
    </div>
  )
}

// ── useChat hook ──────────────────────────────────────────────

export function useChat() {
  const store = useChatStore()
  const { messages, addMessage, updateMessage, reset } = store
  const pending = messages.some((m) => m.role === 'assistant' && (m as AssistantMessage).status === 'thinking')

  const send = async (text: string) => {
    const q = text.trim()
    if (!q || pending) return

    const t = now()
    const userMsg: UserMessage = { id: uid(), role: 'user', content: q, time: t }
    const asstId = uid()
    const asstMsg: AssistantMessage = { id: asstId, role: 'assistant', status: 'thinking', q, startedAt: Date.now() }

    addMessage(userMsg)
    addMessage(asstMsg)

    try {
      const res = await sendMessage(q)
      const refusal = res.tool_calls.length === 0 && res.answer.includes("can only help")
      const nodata = !refusal && res.tool_calls.length === 0 && (res.answer.toLowerCase().includes("couldn't find") || res.answer.toLowerCase().includes("no matching"))
      updateMessage(asstId, {
        status: 'done',
        answer: res.answer,
        tool_calls: res.tool_calls,
        charts: res.charts ?? [],
        insights: res.insights ?? [],
        time: now(),
        refusal,
        nodata,
      })
    } catch {
      updateMessage(asstId, { status: 'error' })
    }
  }

  const retry = async (id: string) => {
    const msg = messages.find((m) => m.id === id) as AssistantMessage | undefined
    if (!msg || msg.role !== 'assistant') return
    updateMessage(id, { status: 'thinking', startedAt: Date.now() })
    try {
      const res = await sendMessage(msg.q ?? '')
      updateMessage(id, {
        status: 'done',
        answer: res.answer,
        tool_calls: res.tool_calls,
        charts: res.charts ?? [],
        insights: res.insights ?? [],
        time: now(),
      })
    } catch {
      updateMessage(id, { status: 'error' })
    }
  }

  return { messages, pending, send, retry, reset }
}

// ── Chat surface (shared between page + panel) ────────────────

export function ChatSurface({ compact = false }: { compact?: boolean }) {
  const { messages, pending, send, retry } = useChat()
  const listRef = useRef<HTMLDivElement>(null)
  const [away, setAway] = useState(false)

  const checkAway = () => {
    const el = listRef.current
    if (el) setAway(el.scrollHeight - el.scrollTop - el.clientHeight > 160)
  }

  useLayoutEffect(() => {
    const el = listRef.current
    if (el) { el.scrollTop = el.scrollHeight; checkAway() }
  }, [])

  useEffect(() => {
    const el = listRef.current
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' })
  }, [messages.length])

  const toLatest = () => listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' })
  const empty = messages.length === 0

  return (
    <div style={{ display: 'flex', flexDirection: 'column', flex: 1, minHeight: 0, position: 'relative' }}>
      {empty ? (
        <EmptyState onPick={send} compact={compact} />
      ) : (
        <div
          ref={listRef}
          onScroll={checkAway}
          role="log"
          aria-live="polite"
          aria-label="Conversation"
          style={{ flex: 1, overflowY: 'auto', minHeight: 0 }}
        >
          <MessageList messages={messages} compact={compact} onRetry={retry} onSuggest={send} />
        </div>
      )}

      {away && !empty && (
        <button onClick={toLatest} style={{ position: 'absolute', left: '50%', transform: 'translateX(-50%)', bottom: compact ? 70 : 96, display: 'inline-flex', alignItems: 'center', gap: 6, height: 32, padding: '0 13px', borderRadius: 99, border: `1px solid ${C.border}`, background: C.surface, color: C.t1, fontSize: 12.5, fontWeight: 500, boxShadow: '0 4px 16px rgba(0,0,0,.12)', cursor: 'pointer', fontFamily: 'inherit', zIndex: 2 }}>
          <DownIcon /> Jump to latest
        </button>
      )}

      <Composer onSend={send} disabled={pending} compact={compact} />
    </div>
  )
}

// ── Ask page ──────────────────────────────────────────────────

export default function Ask() {
  return <ChatSurface />
}
