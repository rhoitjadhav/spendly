import { useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { CheckCircle, XCircle, Loader } from 'lucide-react'
import { fetchDocumentJob, type UploadJob } from '../api/documents'
import { C } from '../lib/theme'

interface Props { jobId: string; onComplete: (job: UploadJob) => void }

export default function DocumentProgress({ jobId, onComplete }: Props) {
  const { data: job } = useQuery({
    queryKey: ['job', jobId],
    queryFn: () => fetchDocumentJob(jobId),
    refetchInterval: (q) => {
      const status = q.state.data?.status
      return status === 'completed' || status === 'failed' ? false : 1500
    },
  })

  useEffect(() => {
    if (job?.status === 'completed' || job?.status === 'failed') onComplete(job)
  }, [job, onComplete])

  if (!job) return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13, color: C.t4 }}>
      <Loader size={14} className="animate-spin" /> Starting...
    </div>
  )

  return (
    <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 14, padding: '20px 24px', display: 'flex', flexDirection: 'column', gap: 10 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
        {job.status === 'completed' && <CheckCircle size={18} style={{ color: 'var(--accent)' }} />}
        {job.status === 'failed' && <XCircle size={18} style={{ color: '#f87171' }} />}
        {(job.status === 'pending' || job.status === 'processing') && <Loader size={18} className="animate-spin" style={{ color: C.accent }} />}
        <span style={{ fontSize: 13, fontWeight: 600, color: C.t2, textTransform: 'capitalize' }}>{job.status}</span>
      </div>
      {job.status === 'completed' && (
        <div style={{ fontSize: 13, color: C.t3, display: 'flex', flexDirection: 'column', gap: 4 }}>
          <p style={{ margin: 0 }}>Parsed: <strong style={{ color: C.t1 }}>{job.total_parsed}</strong> rows</p>
          <p style={{ margin: 0 }}>Saved: <strong style={{ color: C.t1 }}>{job.total_saved}</strong> transactions</p>
          <p style={{ margin: 0 }}>Filtered: <strong style={{ color: C.t1 }}>{(job.total_parsed ?? 0) - (job.total_saved ?? 0) - (job.total_skipped ?? 0)}</strong> (credits / excluded)</p>
          {(job.total_skipped ?? 0) > 0 && (
            <p style={{ margin: 0, color: '#f59e0b' }}>Skipped: <strong>{job.total_skipped}</strong> (duplicates)</p>
          )}
        </div>
      )}
      {job.status === 'failed' && (
        <p style={{ margin: 0, fontSize: 13, color: '#f87171' }}>{job.error}</p>
      )}
    </div>
  )
}
