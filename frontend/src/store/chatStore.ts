import { create } from 'zustand'
import type { ChartData, ToolCall } from '../api/ask'

export interface UserMessage {
  id: string
  role: 'user'
  content: string
  time: string
}

export interface AssistantMessage {
  id: string
  role: 'assistant'
  status: 'thinking' | 'done' | 'error'
  answer?: string
  tool_calls?: ToolCall[]
  charts?: ChartData[]
  insights?: string[]
  time?: string
  refusal?: boolean
  nodata?: boolean
  q?: string
  startedAt?: number
}

export type Message = UserMessage | AssistantMessage

interface ChatStore {
  messages: Message[]
  addMessage: (msg: Message) => void
  updateMessage: (id: string, update: Partial<AssistantMessage>) => void
  reset: () => void
}

export const useChatStore = create<ChatStore>((set) => ({
  messages: [],
  addMessage: (msg) => set((s) => ({ messages: [...s.messages, msg] })),
  updateMessage: (id, update) =>
    set((s) => ({
      messages: s.messages.map((m) => (m.id === id ? ({ ...m, ...update } as Message) : m)),
    })),
  reset: () => set({ messages: [] }),
}))
