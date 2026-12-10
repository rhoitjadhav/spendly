import client from './client'

export interface ToolCall {
  name: string
  arguments: Record<string, unknown>
  error?: string | null
}

export interface ChatApiResponse {
  answer: string
  tool_calls: ToolCall[]
}

export async function sendMessage(query: string): Promise<ChatApiResponse> {
  const { data } = await client.post<ChatApiResponse>('/chat', { query })
  return data
}
