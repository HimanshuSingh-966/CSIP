# API Reference

Base URL: `http://localhost:8000/api/v1`

Interactive docs: http://localhost:8000/docs

## Common Request Body

```json
{
  "nitrogen": 90,
  "phosphorus": 42,
  "potassium": 43,
  "ph": 6.5,
  "humidity": 82,
  "temperature": 21,
  "rainfall": 203,
  "last_crop": "maize"
}
```

## POST /predict-crop

Returns top 3 crops with confidence and explanation.

```json
{
  "predictions": [
    {"crop": "rice", "confidence": 0.94},
    {"crop": "jute", "confidence": 0.03}
  ],
  "explanation": "Based on your soil and climate profile...",
  "feature_contributions": [
    {"feature": "rainfall", "direction": "positive", "description": "..."}
  ]
}
```

## POST /recommend-fertilizer

```json
{
  "recommendations": [
    {
      "product": "Urea (46-0-0)",
      "type": "chemical",
      "reason": "Nitrogen is deficient...",
      "expected_improvement": "...",
      "application_notes": "..."
    }
  ],
  "nutrient_summary": {"nitrogen": "optimal", "phosphorus": "optimal", "potassium": "optimal"}
}
```

## POST /soil-health

Returns `score` (0–100), nutrient/ph/fertility analyses, strengths, weaknesses, and `suggested_actions`.

## POST /crop-rotation

Requires optional `last_crop`. Returns ranked `suggestions` and `principles_applied`.

## POST /analyze

Runs all engines and persists session. Returns unified `AnalyzeResponse`.

## POST /reports/generate

Returns `application/pdf` binary for the request soil input.

## POST /reports/generate-from-analysis

Accepts full `AnalyzeResponse` JSON; returns PDF without re-running engines.
