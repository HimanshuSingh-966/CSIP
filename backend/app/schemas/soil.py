from pydantic import BaseModel, Field


class SoilInput(BaseModel):
    nitrogen: float = Field(..., ge=0, le=140, description="Nitrogen content in soil")
    phosphorus: float = Field(..., ge=0, le=145, description="Phosphorus content in soil")
    potassium: float = Field(..., ge=0, le=205, description="Potassium content in soil")
    ph: float = Field(..., ge=0, le=14, description="Soil pH")
    humidity: float = Field(..., ge=0, le=100, description="Relative humidity %")
    temperature: float = Field(..., ge=-10, le=55, description="Temperature Celsius")
    rainfall: float = Field(..., ge=0, le=500, description="Rainfall mm")
    last_crop: str | None = Field(None, description="Previously grown crop for rotation")


class CropPredictionItem(BaseModel):
    crop: str
    confidence: float


class FeatureContribution(BaseModel):
    feature: str
    direction: str
    description: str


class CropPredictionResponse(BaseModel):
    predictions: list[CropPredictionItem]
    explanation: str
    feature_contributions: list[FeatureContribution]


class FertilizerRecommendation(BaseModel):
    product: str
    type: str
    reason: str
    expected_improvement: str
    application_notes: str


class FertilizerResponse(BaseModel):
    recommendations: list[FertilizerRecommendation]
    nutrient_summary: dict[str, str]


class NutrientAnalysis(BaseModel):
    status: str
    detail: str


class SoilHealthResponse(BaseModel):
    score: float
    nutrient_analysis: dict[str, NutrientAnalysis]
    ph_analysis: NutrientAnalysis
    fertility_analysis: NutrientAnalysis
    strengths: list[str]
    weaknesses: list[str]
    suggested_actions: list[str]


class RotationSuggestion(BaseModel):
    crop: str
    rationale: str
    priority: int


class CropRotationResponse(BaseModel):
    suggestions: list[RotationSuggestion]
    principles_applied: list[str]


class AnalyzeResponse(BaseModel):
    soil_input: SoilInput
    crop_prediction: CropPredictionResponse
    fertilizer: FertilizerResponse
    soil_health: SoilHealthResponse
    crop_rotation: CropRotationResponse
    session_id: int | None = None
