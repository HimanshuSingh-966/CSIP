import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import { z } from 'zod'
import { analyzeSoil, extractPdf } from '../api/client'
import type { SoilInput as SoilInputType } from '../types/api'
import { FileUp, Loader2 } from 'lucide-react'

const soilSchema = z.object({
  nitrogen: z.coerce.number().min(0).max(140),
  phosphorus: z.coerce.number().min(0).max(145),
  potassium: z.coerce.number().min(0).max(205),
  ph: z.coerce.number().min(0).max(14),
  humidity: z.coerce.number().min(0).max(100),
  temperature: z.coerce.number().min(-10).max(55),
  rainfall: z.coerce.number().min(0).max(500),
  last_crop: z.string().optional(),
})

const defaults: SoilInputType = {
  nitrogen: 90,
  phosphorus: 42,
  potassium: 43,
  ph: 6.5,
  humidity: 82,
  temperature: 21,
  rainfall: 203,
  last_crop: '',
}

export function SoilInput() {
  const navigate = useNavigate()
  const [form, setForm] = useState(defaults)
  const [errors, setErrors] = useState<Record<string, string>>({})

  const mutation = useMutation({
    mutationFn: analyzeSoil,
    onSuccess: (data) => {
      sessionStorage.setItem('analysisResult', JSON.stringify(data))
      navigate('/results')
    },
  })

  const extractMutation = useMutation({
    mutationFn: extractPdf,
    onSuccess: (data) => {
      // Auto-fill form fields with extracted parameters
      if (data && data.parameters) {
        const newForm = { ...form }
        const p = data.parameters
        
        // Map backend parameters to frontend form state keys
        if (p.N !== undefined) newForm.nitrogen = p.N
        if (p.P !== undefined) newForm.phosphorus = p.P
        if (p.K !== undefined) newForm.potassium = p.K
        if (p.pH !== undefined) newForm.ph = p.pH
        // Note: the backend returns 12 params but frontend only expects N,P,K,pH,humidity,temp,rainfall
        // For humidity, temperature, rainfall, they might not be in the SHC PDF, so we keep defaults or let user enter.
        
        // Check metadata for last crop
        if (data.metadata && data.metadata.crop) {
          newForm.last_crop = data.metadata.crop
        }
        
        setForm(newForm)
        
        // Optional: you can show a success message or alert with data.confidence_score
        if (data.missing_fields && data.missing_fields.length > 0) {
          console.warn('Missing fields from PDF:', data.missing_fields)
        }
      }
    },
  })

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      extractMutation.mutate(file)
    }
  }

  const handleChange = (field: keyof SoilInputType, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }))
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const parsed = soilSchema.safeParse({
      ...form,
      last_crop: form.last_crop || undefined,
    })
    if (!parsed.success) {
      const fieldErrors: Record<string, string> = {}
      parsed.error.issues.forEach((issue) => {
        const key = String(issue.path[0])
        fieldErrors[key] = issue.message
      })
      setErrors(fieldErrors)
      return
    }
    setErrors({})
    mutation.mutate(parsed.data as SoilInputType)
  }

  const fields: { key: keyof SoilInputType; label: string; unit: string }[] = [
    { key: 'nitrogen', label: 'Nitrogen (N)', unit: 'kg/ha equiv.' },
    { key: 'phosphorus', label: 'Phosphorus (P)', unit: 'kg/ha equiv.' },
    { key: 'potassium', label: 'Potassium (K)', unit: 'kg/ha equiv.' },
    { key: 'ph', label: 'Soil pH', unit: '' },
    { key: 'humidity', label: 'Humidity', unit: '%' },
    { key: 'temperature', label: 'Temperature', unit: '°C' },
    { key: 'rainfall', label: 'Rainfall', unit: 'mm' },
  ]

  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="text-2xl font-bold text-emerald-900 dark:text-emerald-300 mb-2">
        Soil Input Dashboard
      </h1>
      <p className="text-stone-600 dark:text-stone-400 mb-6">
        Enter your soil nutrients and environmental conditions for a full analysis.
      </p>

      {/* PDF Upload Section */}
      <div className="mb-8 rounded-2xl border border-emerald-200 bg-emerald-50 p-6 dark:border-emerald-900/50 dark:bg-emerald-900/10">
        <h2 className="text-lg font-semibold text-emerald-800 dark:text-emerald-400 mb-2">
          Auto-Fill from Soil Health Card
        </h2>
        <p className="text-sm text-stone-600 dark:text-stone-400 mb-4">
          Upload your PDF Soil Health Card or lab report, and we'll extract the parameters for you.
        </p>
        <div className="flex items-center gap-4">
          <label className="flex cursor-pointer items-center justify-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-medium text-emerald-700 shadow-sm border border-emerald-200 hover:bg-emerald-50 dark:border-emerald-800 dark:bg-stone-900 dark:text-emerald-400 dark:hover:bg-stone-800 transition-colors">
            {extractMutation.isPending ? (
              <Loader2 className="h-5 w-5 animate-spin" />
            ) : (
              <FileUp className="h-5 w-5" />
            )}
            {extractMutation.isPending ? 'Extracting...' : 'Upload PDF'}
            <input 
              type="file" 
              accept=".pdf" 
              className="hidden" 
              onChange={handleFileUpload}
              disabled={extractMutation.isPending}
            />
          </label>
          
          {extractMutation.isSuccess && (
            <span className="text-sm font-medium text-emerald-600 dark:text-emerald-400">
              Extraction successful! Form updated.
            </span>
          )}
          {extractMutation.isError && (
            <span className="text-sm font-medium text-red-600 dark:text-red-400">
              Extraction failed. Ensure the API is running.
            </span>
          )}
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6 rounded-2xl border border-stone-200 bg-white p-6 shadow-sm dark:border-stone-800 dark:bg-stone-900">
        <div className="grid gap-4 sm:grid-cols-2">
          {fields.map(({ key, label, unit }) => (
            <div key={key}>
              <label className="block text-sm font-medium mb-1">
                {label} {unit && <span className="text-stone-400">({unit})</span>}
              </label>
              <input
                type="number"
                step="any"
                value={form[key] as number}
                onChange={(e) => handleChange(key, e.target.value)}
                className="w-full rounded-lg border border-stone-300 px-3 py-2 dark:border-stone-600 dark:bg-stone-800"
              />
              {errors[key] && (
                <p className="text-red-600 text-xs mt-1">{errors[key]}</p>
              )}
            </div>
          ))}
        </div>

        <div>
          <label className="block text-sm font-medium mb-1">
            Last Crop Grown (optional)
          </label>
          <input
            type="text"
            placeholder="e.g. rice, maize, cotton"
            value={form.last_crop ?? ''}
            onChange={(e) => handleChange('last_crop', e.target.value)}
            className="w-full rounded-lg border border-stone-300 px-3 py-2 dark:border-stone-600 dark:bg-stone-800"
          />
        </div>

        {mutation.isError && (
          <p className="text-red-600 text-sm">
            Analysis failed. Ensure the API is running at {import.meta.env.VITE_API_URL || 'http://localhost:8000'}.
          </p>
        )}

        <button
          type="submit"
          disabled={mutation.isPending}
          className="w-full rounded-xl bg-emerald-700 py-3 font-medium text-white hover:bg-emerald-800 disabled:opacity-60 dark:bg-emerald-600"
        >
          {mutation.isPending ? 'Analyzing...' : 'Run Full Analysis'}
        </button>
      </form>
    </div>
  )
}
