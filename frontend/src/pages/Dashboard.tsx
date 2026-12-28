
import { useQuery } from '@tanstack/react-query'
import { fetchAnalytics } from '../api/analytics'
import CategoryChart from '../components/CategoryChart'
import DailyChart from '../components/DailyChart'
import FilterBar from '../components/FilterBar'
import MonthSnapshotTile from '../components/MonthSnapshotTile'
import MonthlyChart from '../components/MonthlyChart'
import StatsBar from '../components/StatsBar'
import TopMerchants from '../components/TopMerchants'
import { C } from '../lib/theme'
import { useFilterParams } from '../store/filterStore'

export default function Dashboard() {
  const filters = useFilterParams()

  const monthLabel = new Date().toLocaleString('en-IN', { month: 'short', year: 'numeric' })

  const analytics = useQuery({
    queryKey: ['analytics', filters],
    queryFn: () => fetchAnalytics(filters),
  })
  const data = analytics.data
  const isLoading = analytics.isLoading

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
      {/* Header */}
      <div className="mob-stack" style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: 10 }}>
        <div>
          <h1 style={{ fontSize: 24, fontWeight: 700, color: C.t1, margin: 0, letterSpacing: '-0.5px' }}>Dashboard</h1>
          <p style={{ fontSize: 14, color: C.t4, margin: '4px 0 0' }}>Overview of your UPI spending activity</p>
        </div>
        <div style={{ fontSize: 12, padding: '5px 12px', borderRadius: 99, background: C.accentSub, color: C.accentL, fontWeight: 600, border: `1px solid ${C.accentBdr}` }}>
          {monthLabel}
        </div>
      </div>

      <FilterBar />

      <MonthSnapshotTile data={data?.month_snapshot} isLoading={isLoading} />

      <StatsBar
        data={data?.summary}
        isLoading={isLoading}
        topCategory={data?.by_category?.[0]}
        topMerchant={data?.top_merchants?.[0]}
      />

      {/* Charts row: category (fixed) + daily (flex) */}
      <div className="charts-row" style={{ display: 'flex', gap: 14, alignItems: 'stretch' }}>
        <CategoryChart data={data?.by_category} isLoading={isLoading} />
        <DailyChart data={data?.by_day} isLoading={isLoading} />
      </div>

      <MonthlyChart data={data?.by_month} isLoading={isLoading} />
      <TopMerchants data={data?.top_merchants} isLoading={isLoading} />
    </div>
  )
}