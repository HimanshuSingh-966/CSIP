import { useMemo, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import {
  Bar,
  BarChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { downloadReportFromAnalysis } from '../api/client'
import type { AnalyzeResponse } from '../types/api'

const CHART_COLORS = ['#166534', '#15803d', '#4ade80']

export function Results() {
  const [downloading, setDownloading] = useState(false)

  const analysis = useMemo<AnalyzeResponse | null>(() => {
    const raw = sessionStorage.getItem('analysisResult')
    if (!raw) return null
    try {
      return JSON.parse(raw) as AnalyzeResponse
    } catch {
      return null
    }
  }, [])

  if (!analysis) {
    return <Navigate to="/analyze" replace />
  }

  const chartData = analysis.crop_prediction.predictions.map((p) => ({
    name: p.crop,
    confidence: Math.round(p.confidence * 100),
  }))

  const handleDownload = async () => {
    setDownloading(true)
    try {
      const blob = await downloadReportFromAnalysis(analysis)
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'soil-intelligence-report.pdf'
      a.click()
      URL.revokeObjectURL(url)
    } finally {
      setDownloading(false)
    }
  }

  const score = analysis.soil_health.score
  const scoreColor =
    score >= 80 ? 'text-emerald-600' : score >= 60 ? 'text-amber-600' : 'text-red-600'

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-bold text-emerald-900 dark:text-emerald-300">
          Results Dashboard
        </h1>
        <div className="flex gap-3">
          <button
            type="button"
            onClick={handleDownload}
            disabled={downloading}
            className="rounded-lg border border-emerald-700 px-4 py-2 text-emerald-800 hover:bg-emerald-50 dark:text-emerald-400 dark:hover:bg-emerald-950 disabled:opacity-60"
          >
            {downloading ? 'Generating PDF...' : 'Download PDF Report'}
          </button>
          <Link
            to="/analyze"
            className="rounded-lg bg-emerald-700 px-4 py-2 text-white hover:bg-emerald-800 dark:bg-emerald-600"
          >
            New Analysis
          </Link>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-2xl border border-stone-200 bg-white p-6 dark:border-stone-800 dark:bg-stone-900">
          <h2 className="text-lg font-semibold mb-4">Top Crop Recommendations</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" margin={{ left: 60 }}>
                <XAxis type="number" domain={[0, 100]} unit="%" />
                <YAxis type="category" dataKey="name" width={80} tick={{ fontSize: 12 }} />
                <Tooltip formatter={(v) => [`${v}%`, 'Confidence']} />
                <Bar dataKey="confidence" radius={4}>
                  {chartData.map((_, i) => (
                    <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-4 text-sm text-stone-600 dark:text-stone-400">
            {analysis.crop_prediction.explanation}
          </p>
        </section>

        <section className="rounded-2xl border border-stone-200 bg-white p-6 dark:border-stone-800 dark:bg-stone-900">
          <h2 className="text-lg font-semibold mb-4">Soil Health Score</h2>
          <div className="flex items-center justify-center py-6">
            <div
              className={`text-6xl font-bold ${scoreColor}`}
              aria-label={`Soil health score ${score}`}
            >
              {score}
            </div>
            <span className="text-2xl text-stone-400 ml-1">/100</span>
          </div>
          <p className="text-sm text-stone-600 dark:text-stone-400 mb-4">
            {analysis.soil_health.fertility_analysis.detail}
          </p>
          {analysis.soil_health.strengths.length > 0 && (
            <div className="mb-3">
              <h3 className="text-sm font-medium text-emerald-700 dark:text-emerald-400">
                Strengths
              </h3>
              <ul className="text-sm list-disc pl-5 mt-1 space-y-1">
                {analysis.soil_health.strengths.slice(0, 3).map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </div>
          )}
          {analysis.soil_health.weaknesses.length > 0 && (
            <div>
              <h3 className="text-sm font-medium text-amber-700 dark:text-amber-400">
                Weaknesses
              </h3>
              <ul className="text-sm list-disc pl-5 mt-1 space-y-1">
                {analysis.soil_health.weaknesses.slice(0, 3).map((w, i) => (
                  <li key={i}>{w}</li>
                ))}
              </ul>
            </div>
          )}
        </section>
      </div>

      <section className="rounded-2xl border border-stone-200 bg-white p-6 dark:border-stone-800 dark:bg-stone-900">
        <h2 className="text-lg font-semibold mb-4">Fertilizer Recommendations</h2>
        <div className="grid gap-4 md:grid-cols-2">
          {analysis.fertilizer.recommendations.map((rec, i) => (
            <div
              key={i}
              className="rounded-xl border border-stone-100 p-4 dark:border-stone-700"
            >
              <div className="flex items-center justify-between">
                <h3 className="font-medium">{rec.product}</h3>
                <span className="text-xs rounded-full bg-stone-100 px-2 py-0.5 dark:bg-stone-800">
                  {rec.type}
                </span>
              </div>
              <p className="text-sm mt-2 text-stone-600 dark:text-stone-400">{rec.reason}</p>
              <p className="text-sm mt-1 text-emerald-700 dark:text-emerald-400">
                {rec.expected_improvement}
              </p>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-2xl border border-stone-200 bg-white p-6 dark:border-stone-800 dark:bg-stone-900">
        <h2 className="text-lg font-semibold mb-4">Crop Rotation Plan</h2>
        <div className="space-y-4">
          {analysis.crop_rotation.suggestions.map((s) => (
            <div
              key={s.priority}
              className="flex gap-4 items-start border-l-4 border-emerald-600 pl-4"
            >
              <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-emerald-100 text-emerald-800 font-bold dark:bg-emerald-900 dark:text-emerald-300">
                {s.priority}
              </span>
              <div>
                <h3 className="font-medium capitalize">{s.crop}</h3>
                <p className="text-sm text-stone-600 dark:text-stone-400">{s.rationale}</p>
              </div>
            </div>
          ))}
        </div>
        <p className="mt-4 text-xs text-stone-500">
          Principles: {analysis.crop_rotation.principles_applied.join(' · ')}
        </p>
      </section>

      <section className="rounded-2xl border border-stone-200 bg-white p-6 dark:border-stone-800 dark:bg-stone-900">
        <h2 className="text-lg font-semibold mb-4">Suggested Actions</h2>
        <ul className="list-disc pl-5 space-y-2 text-sm">
          {analysis.soil_health.suggested_actions.map((a, i) => (
            <li key={i}>{a}</li>
          ))}
        </ul>
      </section>
    </div>
  )
}
