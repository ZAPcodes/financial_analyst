'use client'
import { TrendingUp, TrendingDown, AlertTriangle, Shield, Target } from 'lucide-react'
import clsx from 'clsx'

const VERDICT_CONFIG: Record<string, { color: string; bg: string; border: string }> = {
  'Strong Buy': { color: 'text-green-800', bg: 'bg-green-100', border: 'border-green-300' },
  'Buy': { color: 'text-green-700', bg: 'bg-green-50', border: 'border-green-200' },
  'Hold': { color: 'text-amber-700', bg: 'bg-amber-50', border: 'border-amber-200' },
  'Sell': { color: 'text-red-600', bg: 'bg-red-50', border: 'border-red-200' },
  'Strong Sell': { color: 'text-red-800', bg: 'bg-red-100', border: 'border-red-300' },
}

export default function BalanceSheetPanel({ data }: { data: any }) {
  if (!data) return null

  const verdict = data.overall_verdict ?? 'Hold'
  const vc = VERDICT_CONFIG[verdict] ?? VERDICT_CONFIG['Hold']
  const score = data.investor_score ?? 50
  const scoreColor = score >= 70 ? '#1E8449' : score >= 45 ? '#C8A96E' : '#C0392B'
  const circumference = 2 * Math.PI * 45

  const ratios = data.ratios ?? {}
  const metrics = data.key_metrics ?? {}

  const ratioItems = [
    { label: 'Gross Margin', value: ratios.gross_margin_pct, suffix: '%', good: (v: number) => v > 40 },
    { label: 'Net Margin', value: ratios.net_margin_pct, suffix: '%', good: (v: number) => v > 10 },
    { label: 'ROE', value: ratios.roe_pct, suffix: '%', good: (v: number) => v > 15 },
    { label: 'ROA', value: ratios.roa_pct, suffix: '%', good: (v: number) => v > 5 },
    { label: 'Current Ratio', value: ratios.current_ratio, suffix: 'x', good: (v: number) => v >= 1.5 },
    { label: 'Debt / Equity', value: ratios.debt_to_equity, suffix: 'x', good: (v: number) => v < 1 },
    { label: 'Interest Coverage', value: ratios.interest_coverage, suffix: 'x', good: (v: number) => v > 3 },
  ]

  const signalConfig: Record<string, { icon: any; color: string }> = {
    bullish: { icon: TrendingUp, color: 'text-green-700' },
    bearish: { icon: TrendingDown, color: 'text-red-600' },
    neutral: { icon: Target, color: 'text-muted' },
  }

  return (
    <div className="space-y-6 animate-fade-up">
      {/* Verdict Header */}
      <div className={clsx('rounded-2xl border p-6 flex flex-col md:flex-row items-center gap-6', vc.border, vc.bg)}>
        <div className="relative w-28 h-28 shrink-0">
          <svg width="112" height="112" viewBox="0 0 112 112">
            <circle cx="56" cy="56" r="45" fill="none" stroke="#E8E0D0" strokeWidth="8" />
            <circle cx="56" cy="56" r="45" fill="none"
              stroke={scoreColor} strokeWidth="8"
              strokeDasharray={circumference}
              strokeDashoffset={circumference * (1 - score / 100)}
              strokeLinecap="round"
              className="score-ring transition-all duration-1000"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="font-display text-2xl font-bold" style={{ color: scoreColor }}>{score}</span>
            <span className="text-xs text-muted">/ 100</span>
          </div>
        </div>
        <div className="flex-1 text-center md:text-left">
          <p className="text-xs uppercase tracking-widest text-muted mb-1">Investor Verdict</p>
          <p className={clsx('font-display text-3xl font-bold', vc.color)}>{verdict}</p>
          <p className="text-sm text-ink mt-2 leading-relaxed">{data.verdict_reasoning}</p>
          {data.company_overview && (
            <p className="mt-2 text-xs text-muted">
              {data.company_overview.name} · {data.company_overview.sector} · {data.company_overview.fiscal_period}
            </p>
          )}
        </div>
      </div>

      {/* Key Metrics */}
      {Object.values(metrics).some(v => v != null) && (
        <div className="rounded-2xl border border-border bg-white p-6">
          <h3 className="font-display text-lg font-semibold mb-4">Key Financials</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              { label: 'Revenue', value: metrics.revenue },
              { label: 'Net Profit', value: metrics.net_profit },
              { label: 'Total Assets', value: metrics.total_assets },
              { label: 'Total Debt', value: metrics.total_debt },
              { label: 'Equity', value: metrics.equity },
              { label: 'Cash', value: metrics.cash_and_equivalents },
            ].filter(m => m.value != null).map(m => (
              <div key={m.label} className="text-center p-3 rounded-xl bg-surface border border-border">
                <p className="text-xs text-muted uppercase tracking-wider">{m.label}</p>
                <p className="font-display text-base font-semibold mt-1 text-ink">
                  {Number(m.value).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Ratios */}
      <div className="rounded-2xl border border-border bg-white p-6">
        <h3 className="font-display text-lg font-semibold mb-4">Financial Ratios</h3>
        <div className="space-y-3">
          {ratioItems.filter(r => r.value != null).map(r => {
            const isGood = r.good(Number(r.value))
            return (
              <div key={r.label} className="flex items-center justify-between">
                <span className="text-sm text-muted w-36">{r.label}</span>
                <div className="flex-1 mx-4 h-2 rounded-full bg-border overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all duration-700"
                    style={{
                      width: `${Math.min(100, Math.abs(Number(r.value)) * 2)}%`,
                      backgroundColor: isGood ? '#1E8449' : '#C0392B'
                    }}
                  />
                </div>
                <span className={clsx('text-sm font-mono font-medium w-16 text-right', isGood ? 'text-green-700' : 'text-red-600')}>
                  {Number(r.value).toFixed(1)}{r.suffix}
                </span>
              </div>
            )
          })}
        </div>
      </div>

      {/* Investment Signals */}
      {data.investment_signals?.length > 0 && (
        <div className="rounded-2xl border border-border bg-white p-6">
          <h3 className="font-display text-lg font-semibold mb-4">Investment Signals</h3>
          <div className="space-y-2">
            {data.investment_signals.map((s: any, i: number) => {
              const cfg = signalConfig[s.type] ?? signalConfig.neutral
              const Icon = cfg.icon
              return (
                <div key={i} className="flex items-start gap-3 p-3 rounded-lg border border-border">
                  <Icon className={clsx('w-4 h-4 mt-0.5 shrink-0', cfg.color)} />
                  <p className="text-sm text-ink">{s.signal}</p>
                  <span className={clsx(
                    'ml-auto text-xs px-2 py-0.5 rounded-full shrink-0',
                    s.importance === 'high' ? 'bg-red-100 text-red-700' :
                    s.importance === 'medium' ? 'bg-amber-100 text-amber-700' : 'bg-gray-100 text-gray-600'
                  )}>{s.importance}</span>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Bull / Bear Case */}
      <div className="grid md:grid-cols-2 gap-4">
        <div className="rounded-2xl border border-green-200 bg-green-50 p-5">
          <h3 className="font-display font-semibold text-green-800 mb-2 flex items-center gap-2">
            <TrendingUp className="w-4 h-4" /> Bull Case
          </h3>
          <p className="text-sm text-green-800 leading-relaxed">{data.bull_case}</p>
        </div>
        <div className="rounded-2xl border border-red-200 bg-red-50 p-5">
          <h3 className="font-display font-semibold text-red-700 mb-2 flex items-center gap-2">
            <TrendingDown className="w-4 h-4" /> Bear Case
          </h3>
          <p className="text-sm text-red-700 leading-relaxed">{data.bear_case}</p>
        </div>
      </div>

      {/* Red Flags + Strengths */}
      <div className="grid md:grid-cols-2 gap-4">
        {data.red_flags?.length > 0 && (
          <div className="rounded-2xl border border-border bg-white p-5">
            <h3 className="font-display font-semibold mb-3 flex items-center gap-2 text-red-600">
              <AlertTriangle className="w-4 h-4" /> Red Flags
            </h3>
            <ul className="space-y-1">
              {data.red_flags.map((f: string, i: number) => (
                <li key={i} className="text-sm text-red-600">• {f}</li>
              ))}
            </ul>
          </div>
        )}
        {data.strengths?.length > 0 && (
          <div className="rounded-2xl border border-border bg-white p-5">
            <h3 className="font-display font-semibold mb-3 flex items-center gap-2 text-green-700">
              <Shield className="w-4 h-4" /> Strengths
            </h3>
            <ul className="space-y-1">
              {data.strengths.map((s: string, i: number) => (
                <li key={i} className="text-sm text-green-700">• {s}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  )
}
