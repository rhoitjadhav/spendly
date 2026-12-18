import client from './client'

export interface ToolCall {
  name: string
  arguments: Record<string, unknown>
  error?: string | null
}

export interface ChartData {
  type: 'bar' | 'column' | 'line' | 'area' | 'donut'
  title: string
  labels: string[]
  values: number[]
  unit: string
}

export interface ChatApiResponse {
  answer: string
  tool_calls: ToolCall[]
  charts: ChartData[]
  insights: string[]
}

export async function sendMessage(query: string): Promise<ChatApiResponse> {
  const { data } = await client.post<ChatApiResponse>('/chat', { query })
  return data
}
