# Crop Recommendation Dataset

## Source

- **Primary URL:** [Gladiator07/Harvestify](https://github.com/Gladiator07/Harvestify/blob/master/Data-processed/crop_recommendation.csv)
- **Origin:** Indian Chamber of Food and Agriculture data, widely used on Kaggle
- **Rows:** ~2,200
- **Classes:** 22 crops

## Columns

| Column | Description |
|--------|-------------|
| N | Nitrogen content in soil |
| P | Phosphorus content in soil |
| K | Potassium content in soil |
| temperature | Temperature (°C) |
| humidity | Relative humidity (%) |
| ph | Soil pH |
| rainfall | Rainfall (mm) |
| label | Recommended crop |

## Usage

```bash
python scripts/download_dataset.py
python scripts/validate_dataset.py
python scripts/preprocess.py
python scripts/feature_engineering.py
python scripts/train_and_evaluate.py
```

## License

Use for research and educational purposes. Verify commercial use with original data publishers.
