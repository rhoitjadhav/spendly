import client from './client'

export interface SummaryStats {
  total_spend: string
  transaction_count: number
  avg_per_month: string
  avg_per_day: string
}

export interface CategoryStat { category: string; total: string; count: number }
export interface MonthStat { month: string; total: string; count: number }
export interface DayStat { day: string; total: string; count: number }
export interface MerchantStat { merchant: string; total: string; count: number }

export interface MonthSnapshot {
  month_name: string
  days_elapsed: number
  days_left: number
  current_total: string
  last_month_total: string
  pct_change: string
  top_category: string
  top_category_amount: string
  top_category_pct: string
  biggest_jump_category: string | null
  biggest_jump_amount: string
}

export interface AnalyticsSummary {
  summary: SummaryStats
  by_category: CategoryStat[]
  by_month: MonthStat[]
  by_day: DayStat[]
  top_merchants: MerchantStat[]
  month_snapshot: MonthSnapshot
}

export interface AnalyticsFilters {
  category?: string
  start?: string
  end?: string
  search?: string
}

export const fetchAnalytics = (f: AnalyticsFilters) =>
  client.get<AnalyticsSummary>('/analytics/summary', { params: f }).then(r => r.data)
