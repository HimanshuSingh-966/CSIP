# Feature Engineering & Soil Health Formula

## Derived ML Features

| Feature | Formula | Purpose |
|---------|---------|---------|
| npk_sum | N + P + K | Total nutrient load |
| npk_ratio | N / (P + K + ε) | Nitrogen dominance |
| rainfall_per_temp | rainfall / (temperature + ε) | Moisture-temperature balance |
| temp_humidity_index | temperature × humidity / 100 | Climate comfort index |
| ph_deviation | \|pH − 6.5\| | Distance from neutral-optimal |

## Soil Health Score (0–100)

Weighted composite:

| Component | Weight | Method |
|-----------|--------|--------|
| NPK balance | 35% | Average range-fit score for N (50–90), P (35–70), K (30–60) |
| pH suitability | 25% | Optimal band 6.0–7.5 |
| Moisture (humidity) | 20% | Optimal band 50–80% |
| Climate | 20% | Temperature 18–32°C and rainfall 80–250 mm |

Range-fit uses linear decay outside optimal bounds.

## Model Selection

Best model selected by **macro F1** on hold-out test set; tie-break by training latency.

Current best: **Random Forest** (see `models/evaluation_report.md`).
