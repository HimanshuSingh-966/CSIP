import axios from 'axios'
import type { AnalyzeResponse, SoilInput } from '../types/api'

const baseURL = import.meta.env.VITE_API_URL || ''

export const api = axios.create({
  baseURL,
  headers: { 'Content-Type': 'application/json' },
})

export async function analyzeSoil(input: SoilInput): Promise<AnalyzeResponse> {
  const { data } = await api.post<AnalyzeResponse>('/api/v1/analyze', input)
  return data
}

export async function extractPdf(file: File): Promise<any> {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post('/api/v1/extract-pdf', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function downloadReport(input: SoilInput): Promise<Blob> {
  const { data } = await api.post('/api/v1/reports/generate', input, {
    responseType: 'blob',
  })
  return data
}

export async function downloadReportFromAnalysis(
  analysis: AnalyzeResponse,
): Promise<Blob> {
  const { data } = await api.post(
    '/api/v1/reports/generate-from-analysis',
    analysis,
    { responseType: 'blob' },
  )
  return data
}
