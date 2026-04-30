'use client'
import { useState } from 'react'
import { Brain, BarChart2, MessageSquare, TrendingUp, Loader, ChevronRight, RefreshCw } from 'lucide-react'
import clsx from 'clsx'
import UploadZone from '@/components/UploadZone'
import AnalysisPanel from '@/components/AnalysisPanel'
import BalanceSheetPanel from '@/components/BalanceSheetPanel'
import ChatPanel from '@/components/ChatPanel'
import { uploadDocument, analyzeDocument, analyzeBalanceSheet } from '@/lib/api'

type Tab = 'analysis' | 'investor' | 'chat'
type Step = 'upload' | 'analyzing' | 'done'

const AGENTS = [
  { id: 1, name: 'Parser Agent', desc: 'Extracting document structure' },
  { id: 2, name: 'Analysis Agent', desc: 'Finding patterns & anomalies' },
  { id: 3, name: 'Insight Agent', desc: 'Generating recommendations' },
  { id: 4, name: 'Vector Store', desc: 'Building RAG index for Q&A' },
]

export default function Home() {
  const [step, setStep] = useState<Step>('upload')
  const [sessionId, setSessionId] = useState('')
  const [filename, setFilename] = useState('')
  const [analysisData, setAnalysisData] = useState<any>(null)
  const [balanceSheetData, setBalanceSheetData] = useState<any>(null)
  const [tab, setTab] = useState<Tab>('analysis')
  const [uploading, setUploading] = useState(false)
  const [agentStep, setAgentStep] = useState(0)
  const [error, setError] = useState('')
  const [loadingInvestor, setLoadingInvestor] = useState(false)

  const handleUpload = async (file: File) => {
    setUploading(true)
    setError('')
    try {
      const res = await uploadDocument(file)
      setSessionId(res.session_id)
      setFilename(file.name)
      setStep('analyzing')
      setUploading(false)
      await runAnalysis(res.session_id)
    } catch (e: any) {
      setError(e.message)
      setUploading(false)
    }
  }

  const runAnalysis = async (sid: string) => {
    // Animate agent steps while awaiting the real pipeline
    const stepAnimation = async () => {
      for (let i = 1; i <= 4; i++) {
        setAgentStep(i)
        await new Promise(r => setTimeout(r, 2500))
      }
    }

    try {
      // Run animation and API call in parallel
      const [, result] = await Promise.all([
        stepAnimation(),
        analyzeDocument(sid),
      ])
      // Ensure all steps show complete
      setAgentStep(5)
      setAnalysisData(result)
      setStep('done')
    } catch (e: any) {
      setError(e.message || 'Analysis failed. Please try again.')
      setStep('upload')
    }
  }

  const handleInvestorTab = async () => {
    setTab('investor')
    setError('')
    if (balanceSheetData || !sessionId) return
    setLoadingInvestor(true)
    try {
      const result = await analyzeBalanceSheet(sessionId)
      setBalanceSheetData(result)
    } catch (e: any) {
      setError(e.message)
    } finally {
      setLoadingInvestor(false)
    }
  }

  const reset = () => {
    setStep('upload')
    setSessionId('')
    setFilename('')
    setAnalysisData(null)
    setBalanceSheetData(null)
    setTab('analysis')
    setAgentStep(0)
    setError('')
  }

  return (
    <div className="min-h-screen bg-surface">
      {/* Header */}
      <header className="border-b border-border bg-white/80 backdrop-blur sticky top-0 z-50">
        <div className="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-ink flex items-center justify-center">
              <Brain className="w-4 h-4 text-accent" />
            </div>
            <div>
              <span className="font-display font-bold text-ink text-lg">FinSight</span>
              <span className="text-muted text-sm ml-2">Multi-Agent Financial Analyst</span>
            </div>
          </div>
          {step === 'done' && (
            <button onClick={reset} className="flex items-center gap-2 text-sm text-muted hover:text-ink transition-colors">
              <RefreshCw className="w-4 h-4" /> New Analysis
            </button>
          )}
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 py-10">
        {/* Upload Step */}
        {step === 'upload' && (
          <div className="animate-fade-up">
            <div className="text-center mb-10">
              <h1 className="font-display text-4xl md:text-5xl font-bold text-ink leading-tight">
                Understand your finances<br />
                <span className="text-accent">in seconds</span>
              </h1>
              <p className="text-muted mt-4 text-lg max-w-xl mx-auto">
                Upload any financial document. Four specialized AI agents collaborate to surface insights, anomalies, and investor signals automatically.
              </p>
            </div>

            {/* Agent diagram */}
            <div className="flex items-center justify-center gap-2 mb-10 flex-wrap">
              {AGENTS.map((a, i) => (
                <div key={a.id} className="flex items-center gap-2">
                  <div className="text-center px-4 py-2 rounded-xl border border-border bg-white text-xs">
                    <p className="font-medium text-ink">{a.name}</p>
                  </div>
                  {i < AGENTS.length - 1 && <ChevronRight className="w-4 h-4 text-muted shrink-0" />}
                </div>
              ))}
            </div>

            <UploadZone onUpload={handleUpload} loading={uploading} />
            {error && <p className="text-center text-red-600 text-sm mt-4">{error}</p>}
          </div>
        )}

        {/* Analyzing Step */}
        {step === 'analyzing' && (
          <div className="animate-fade-up max-w-md mx-auto text-center">
            <div className="w-16 h-16 rounded-2xl bg-ink flex items-center justify-center mx-auto mb-6">
              <Brain className="w-8 h-8 text-accent animate-pulse" />
            </div>
            <h2 className="font-display text-2xl font-semibold mb-2">Agents at work</h2>
            <p className="text-muted text-sm mb-8">Analysing <span className="font-medium text-ink">{filename}</span></p>

            <div className="space-y-3 text-left">
              {AGENTS.map((a) => (
                <div key={a.id} className={clsx(
                  'flex items-center gap-4 rounded-xl border p-4 transition-all duration-500',
                  agentStep > a.id ? 'border-green-200 bg-green-50'
                  : agentStep === a.id ? 'border-accent bg-accent/5'
                  : 'border-border bg-white opacity-40'
                )}>
                  <div className={clsx(
                    'w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold transition-all',
                    agentStep > a.id ? 'bg-green-500 text-white'
                    : agentStep === a.id ? 'bg-accent text-white'
                    : 'bg-border text-muted'
                  )}>
                    {agentStep > a.id ? '✓' : a.id}
                  </div>
                  <div>
                    <p className="font-medium text-sm text-ink">{a.name}</p>
                    <p className="text-xs text-muted">{a.desc}</p>
                  </div>
                  {agentStep === a.id && (
                    <Loader className="w-4 h-4 animate-spin text-accent ml-auto" />
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Results Step */}
        {step === 'done' && analysisData && (
          <div className="animate-fade-up">
            <div className="flex items-center justify-between mb-6">
              <div>
                <p className="text-xs text-muted uppercase tracking-wider">Analysed document</p>
                <h2 className="font-display text-xl font-semibold text-ink">{filename}</h2>
              </div>
              {/* Tabs */}
              <div className="flex gap-1 p-1 rounded-xl border border-border bg-white">
                {([
                  { id: 'analysis', label: 'Analysis', icon: BarChart2, onClick: () => { setTab('analysis'); setError(''); } },
                  { id: 'investor', label: 'Investor View', icon: TrendingUp, onClick: handleInvestorTab },
                  { id: 'chat', label: 'Chat', icon: MessageSquare, onClick: () => { setTab('chat'); setError(''); } },
                ] as const).map(t => (
                  <button
                    key={t.id}
                    onClick={t.onClick}
                    className={clsx(
                      'flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all',
                      tab === t.id ? 'bg-ink text-paper' : 'text-muted hover:text-ink'
                    )}
                  >
                    <t.icon className="w-4 h-4" />
                    {t.label}
                  </button>
                ))}
              </div>
            </div>
            
            {error && (
              <div className="mb-6 p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
                {error}
              </div>
            )}

            {tab === 'analysis' && <AnalysisPanel data={analysisData} />}

            {tab === 'investor' && (
              loadingInvestor
                ? <div className="flex items-center justify-center gap-3 py-20 text-muted">
                    <Loader className="w-5 h-5 animate-spin" />
                    Running investor analysis…
                  </div>
                : <BalanceSheetPanel data={balanceSheetData} />
            )}

            {tab === 'chat' && <ChatPanel sessionId={sessionId} />}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="text-center py-8 text-xs text-muted border-t border-border mt-16">
        FinSight · Multi-Agent Financial Analyst · Powered by Gemini 2.5 Flash + LangGraph
      </footer>
    </div>
  )
}
