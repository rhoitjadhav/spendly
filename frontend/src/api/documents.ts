import client from './client'
import type { TransactionFilters } from './transactions'

export interface UploadJob {
  id: string
  filename: string
  source: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  error: string | null
  total_parsed: number | null
  total_saved: number | null
  total_skipped: number | null
  created_at: string
}

export async function uploadDocument(file: File, source: string): Promise<UploadJob> {
  const form = new FormData()
  form.append('file', file)
  form.append('source', source)
  const { data } = await client.post<UploadJob>('/documents', form, {
    headers: { 'Content-Type': undefined },
  })
  return data
}

export async function fetchDocumentJob(jobId: string): Promise<UploadJob> {
  const { data } = await client.get<UploadJob>(`/documents/${jobId}`)
  return data
}

export function buildExportUrl(filters: TransactionFilters): string {
  const params = new URLSearchParams()
  if (filters.category) params.set('category', filters.category)
  if (filters.start) params.set('start', filters.start)
  if (filters.end) params.set('end', filters.end)
  if (filters.search) params.set('search', filters.search)
  return `/api/v1/documents/export?${params.toString()}`
}
