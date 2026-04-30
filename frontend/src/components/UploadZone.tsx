'use client'
import { useCallback, useState } from 'react'
import { Upload, FileText, AlertCircle } from 'lucide-react'
import clsx from 'clsx'

interface UploadZoneProps {
  onUpload: (file: File) => void
  loading: boolean
}

export default function UploadZone({ onUpload, loading }: UploadZoneProps) {
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState('')

  const validate = (file: File) => {
    const allowed = ['.pdf', '.csv', '.xlsx', '.xls']
    const ext = '.' + file.name.split('.').pop()?.toLowerCase()
    if (!allowed.includes(ext)) {
      setError(`Unsupported file type. Use: ${allowed.join(', ')}`)
      return false
    }
    if (file.size > 20 * 1024 * 1024) {
      setError('File too large. Max 20MB.')
      return false
    }
    setError('')
    return true
  }

  const handleFile = useCallback((file: File) => {
    if (validate(file)) onUpload(file)
  }, [onUpload])

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }, [handleFile])

  return (
    <div className="w-full max-w-xl mx-auto">
      <label
        className={clsx(
          'drop-zone flex flex-col items-center justify-center gap-4 rounded-2xl p-12 cursor-pointer',
          dragging && 'active',
          loading && 'opacity-60 pointer-events-none'
        )}
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
      >
        <input
          type="file"
          className="hidden"
          accept=".pdf,.csv,.xlsx,.xls"
          onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
          disabled={loading}
        />

        <div className="w-16 h-16 rounded-full bg-accent/10 flex items-center justify-center">
          {loading
            ? <div className="w-8 h-8 border-2 border-accent border-t-transparent rounded-full animate-spin" />
            : <Upload className="w-8 h-8 text-accent" />
          }
        </div>

        <div className="text-center">
          <p className="font-display text-xl font-semibold text-ink">
            {loading ? 'Uploading…' : 'Drop your financial document'}
          </p>
          <p className="text-muted text-sm mt-1">
            PDF, CSV, or Excel · Max 20MB
          </p>
        </div>

        <div className="flex gap-3">
          {['Bank Statement', 'Balance Sheet', 'P&L', 'Invoice'].map(t => (
            <span key={t} className="px-2 py-1 text-xs rounded-full border border-border text-muted">
              {t}
            </span>
          ))}
        </div>
      </label>

      {error && (
        <div className="mt-3 flex items-center gap-2 text-red-500 text-sm">
          <AlertCircle className="w-4 h-4" />
          {error}
        </div>
      )}
    </div>
  )
}
