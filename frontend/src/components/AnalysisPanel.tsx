'use client'
import { TrendingUp, TrendingDown, Minus, AlertTriangle, CheckCircle, Info } from 'lucide-react'
import clsx from 'clsx'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from 'recharts'

interface AnalysisResult {
  parsed_summary: any
  analysis: any
  insights: any
}

export default function AnalysisPanel({ data }: { data: AnalysisResult }) {
  const { parsed_summary, analysis, insights } = data

  const score = insights?.health_score ?? 50
  const scoreColor = score >= 70 ? '#1E8449' : score >= 45 ? '#C8A96E' : '#C0392B'
  const circumference = 2 * Math.PI * 45

  const insightTypeConfig: Record<string, { icon: any; color: string; bg: string }> = {
    warning: { icon: AlertTriangle, color: 'text-amber-600', bg: 'bg-amber-50 border-amber-200' },
    opportunity: { icon: TrendingUp, color: 'text-green-700', bg: 'bg-green-50 border-green-200' },
    positive: { icon: CheckCircle, color: 'text-blue-700', bg: 'bg-blue-50 border-blue-200' },
    neutral: { icon: Info, color: 'text-gray-600', bg: 'bg-gray-50 border-gray-200' },
  }

  const trendDir = (d: string) =>
    d === 'up' ? <TrendingUp className="w-4 h-4 text-green-600" />
    : d === 'down' ? <TrendingDown className="w-4 h-4 text-red-600" />
    : <Minus className="w-4 h-4 text-muted" />

  const categoryData = (analysis?.top_categories ?? []).map((c: any) => ({
    name: c.category?.slice(0, 12),
    value: Math.abs(c.amount ?? 0),
  }))

  const COLORS = ['#C8A96E', '#9B7B3F', '#0D0D0D', '#6B6456', '#E8E0D0']

  return (
    <div className="space-y-6 animate-fade-up">

      {/* Health Score + Headline */}
      <div className="rounded-2xl border border-border bg-white p-6 flex flex-col md:flex-row items-center gap-6">
        <div className="relative w-28 h-28 shrink-0">
          <svg width="112" height="112" viewBox="0 0 112 112">
            <circle cx="56" cy="56" r="45" fill="none" stroke="#E8E0D0" strokeWidth="8" />
            <circle
              cx="56" cy="56" r="45" fill="none"
              stroke={scoreColor} strokeWidth="8"
              strokeDasharray={circumference}
              strokeDashoffset={circumference * (1 - score / 100)}
              strokeLinecap="round"
              className="score-ring transition-all duration-1000"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="font-display text-2xl font-bold" style={{ color: scoreColor }}>{score}</span>
            <span className="text-xs text-muted">/100</span>
          </div>
        </div>
        <div className="flex-1 text-center md:text-left">
          <p className="text-xs uppercase tracking-widest text-muted mb-1">Financial Health</p>
          <p className="font-display text-xl font-semibold"
            style={{ color: scoreColor }}>{insights?.health_label}</p>
          <p className="text-ink mt-2 text-sm leading-relaxed">{insights?.headline}</p>
          {parsed_summary?.document_type && (
            <span className="mt-3 inline-block px-3 py-1 text-xs rounded-full border border-border text-muted">
              {parsed_summary.document_type} · {parsed_summary.entity_name ?? 'Unknown Entity'} · {parsed_summary.currency ?? ''}
            </span>
          )}
        </div>
      </div>

      {/* Key Figures */}
      {(analysis?.total_inflow || analysis?.total_outflow || analysis?.net_position) && (
        <div className="grid grid-cols-3 gap-3">
          {[
            { label: 'Total Inflow', value: analysis.total_inflow, pos: true },
            { label: 'Total Outflow', value: analysis.total_outflow, pos: false },
            { label: 'Net Position', value: analysis.net_position, pos: (analysis.net_position ?? 0) >= 0 },
          ].map(({ label, value, pos }) => (
            <div key={label} className="rounded-xl border border-border bg-white p-4 text-center">
              <p className="text-xs text-muted uppercase tracking-wider">{label}</p>
              <p className={clsx('font-display text-lg font-semibold mt-1', pos ? 'text-green-700' : 'text-red-600')}>
                {value != null ? value.toLocaleString(undefined, { maximumFractionDigits: 0 }) : '—'}
              </p>
            </div>
          ))}
        </div>
      )}

      {/* Key Insights */}
      {insights?.key_insights?.length > 0 && (
        <div>
          <h3 className="font-display text-lg font-semibold mb-3">Key Insights</h3>
          <div className="space-y-2">
            {insights.key_insights.map((ins: any, i: number) => {
              const cfg = insightTypeConfig[ins.type] ?? insightTypeConfig.neutral
              const Icon = cfg.icon
              return (
                <div key={i} className={clsx('flex gap-3 rounded-xl border p-4', cfg.bg)}>
                  <Icon className={clsx('w-5 h-5 shrink-0 mt-0.5', cfg.color)} />
                  <div>
                    <p className="font-medium text-sm text-ink">{ins.title}</p>
                    <p className="text-sm text-muted mt-0.5">{ins.detail}</p>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Category Chart */}
      {categoryData.length > 0 && (
        <div className="rounded-2xl border border-border bg-white p-6">
          <h3 className="font-display text-lg font-semibold mb-4">Top Categories</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={categoryData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
              <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#6B6456' }} />
              <YAxis tick={{ fontSize: 11, fill: '#6B6456' }} />
              <Tooltip
                contentStyle={{ fontFamily: 'DM Sans', fontSize: 12, borderRadius: 8, border: '1px solid #E8E0D0' }}
              />
              <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                {categoryData.map((_: any, index: number) => (
                  <Cell key={index} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Trends */}
      {analysis?.trends?.length > 0 && (
        <div className="rounded-2xl border border-border bg-white p-6">
          <h3 className="font-display text-lg font-semibold mb-3">Trends</h3>
          <div className="space-y-3">
            {analysis.trends.map((t: any, i: number) => (
              <div key={i} className="flex items-start gap-3">
                <div className="mt-0.5">{trendDir(t.direction)}</div>
                <div>
                  <span className="text-xs font-medium text-accent">{t.period}</span>
                  <p className="text-sm text-ink">{t.observation}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Risk Flags + Positives */}
      <div className="grid md:grid-cols-2 gap-4">
        {analysis?.risk_flags?.length > 0 && (
          <div className="rounded-2xl border border-red-200 bg-red-50 p-5">
            <h3 className="font-display font-semibold text-red-700 mb-3 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4" /> Risk Flags
            </h3>
            <ul className="space-y-1">
              {analysis.risk_flags.map((f: string, i: number) => (
                <li key={i} className="text-sm text-red-700">• {f}</li>
              ))}
            </ul>
          </div>
        )}
        {analysis?.positive_signals?.length > 0 && (
          <div className="rounded-2xl border border-green-200 bg-green-50 p-5">
            <h3 className="font-display font-semibold text-green-700 mb-3 flex items-center gap-2">
              <CheckCircle className="w-4 h-4" /> Positives
            </h3>
            <ul className="space-y-1">
              {analysis.positive_signals.map((s: string, i: number) => (
                <li key={i} className="text-sm text-green-700">• {s}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Recommended Actions */}
      {insights?.recommended_actions?.length > 0 && (
        <div className="rounded-2xl border border-border bg-white p-6">
          <h3 className="font-display text-lg font-semibold mb-3">Recommended Actions</h3>
          <ol className="space-y-2">
            {insights.recommended_actions.map((a: string, i: number) => (
              <li key={i} className="flex gap-3 text-sm text-ink">
                <span className="w-5 h-5 rounded-full bg-accent/20 text-accent-dark flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">{i + 1}</span>
                {a}
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  )
}
