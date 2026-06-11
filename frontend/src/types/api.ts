export interface SoilInput {
  nitrogen: number
  phosphorus: number
  potassium: number
  ph: number
  humidity: number
  temperature: number
  rainfall: number
  last_crop?: string | null
}

export interface CropPredictionItem {
  crop: string
  confidence: number
}

export interface FeatureContribution {
  feature: string
  direction: string
  description: string
}

export interface CropPredictionResponse {
  predictions: CropPredictionItem[]
  explanation: string
  feature_contributions: FeatureContribution[]
}

export interface FertilizerRecommendation {
  product: string
  type: string
  reason: string
  expected_improvement: string
  application_notes: string
}

export interface FertilizerResponse {
  recommendations: FertilizerRecommendation[]
  nutrient_summary: Record<string, string>
}

export interface NutrientAnalysis {
  status: string
  detail: string
}

export interface SoilHealthResponse {
  score: number
  nutrient_analysis: Record<string, NutrientAnalysis>
  ph_analysis: NutrientAnalysis
  fertility_analysis: NutrientAnalysis
  strengths: string[]
  weaknesses: string[]
  suggested_actions: string[]
}

export interface RotationSuggestion {
  crop: string
  rationale: string
  priority: number
}

export interface CropRotationResponse {
  suggestions: RotationSuggestion[]
  principles_applied: string[]
}

export interface AnalyzeResponse {
  soil_input: SoilInput
  crop_prediction: CropPredictionResponse
  fertilizer: FertilizerResponse
  soil_health: SoilHealthResponse
  crop_rotation: CropRotationResponse
  session_id: number | null
}
