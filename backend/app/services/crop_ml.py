from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
from huggingface_hub import hf_hub_download

from app.config import get_settings
from app.schemas.soil import CropPredictionItem, CropPredictionResponse, FeatureContribution, SoilInput

FEATURE_LABELS = {
    "n": "Nitrogen",
    "p": "Phosphorus",
    "k": "Potassium",
    "temperature": "Temperature",
    "humidity": "Humidity",
    "ph": "pH",
    "rainfall": "Rainfall",
    "npk_sum": "Total NPK",
    "npk_ratio": "NPK ratio",
    "rainfall_per_temp": "Rainfall per temperature",
    "temp_humidity_index": "Temperature-humidity index",
    "ph_deviation": "pH deviation from optimal",
}


def _engineer_row(soil: SoilInput) -> dict[str, float]:
    n, p, k = soil.nitrogen, soil.phosphorus, soil.potassium
    return {
        "n": n,
        "p": p,
        "k": k,
        "temperature": soil.temperature,
        "humidity": soil.humidity,
        "ph": soil.ph,
        "rainfall": soil.rainfall,
        "npk_sum": n + p + k,
        "npk_ratio": n / (p + k + 1e-6),
        "rainfall_per_temp": soil.rainfall / (soil.temperature + 1e-6),
        "temp_humidity_index": soil.temperature * soil.humidity / 100.0,
        "ph_deviation": abs(soil.ph - 6.5),
    }


@lru_cache
def _load_metadata() -> dict:
    settings = get_settings()
    path = hf_hub_download(repo_id=settings.hf_model_repo, filename="metadata.json")
    return json.loads(Path(path).read_text())


@lru_cache
def _load_model():
    settings = get_settings()
    path = hf_hub_download(repo_id=settings.hf_model_repo, filename="crop_classifier.joblib")
    return joblib.load(path)


class CropMLService:
    def __init__(self) -> None:
        self.model = _load_model()
        self.metadata = _load_metadata()
        self.feature_columns: list[str] = self.metadata["feature_columns"]
        self.classes: list[str] = self.metadata["classes"]

    def _vectorize(self, soil: SoilInput) -> np.ndarray:
        row = _engineer_row(soil)
        return np.array([[row[col] for col in self.feature_columns]])

    def predict_top_k(self, soil: SoilInput, k: int = 3) -> CropPredictionResponse:
        X = self._vectorize(soil)
        proba = self.model.predict_proba(X)[0]
        classes = list(self.model.named_steps["clf"].classes_)
        top_indices = np.argsort(proba)[::-1][:k]

        predictions = [
            CropPredictionItem(crop=str(classes[i]), confidence=round(float(proba[i]), 4))
            for i in top_indices
        ]

        top_crop = predictions[0].crop
        contributions = self._explain(soil, top_crop)
        explanation = self._build_explanation(soil, predictions, contributions)

        return CropPredictionResponse(
            predictions=predictions,
            explanation=explanation,
            feature_contributions=contributions,
        )

    def _explain(self, soil: SoilInput, top_crop: str) -> list[FeatureContribution]:
        contributions: list[FeatureContribution] = []
        row = _engineer_row(soil)

        if soil.rainfall > 150:
            contributions.append(
                FeatureContribution(
                    feature="rainfall",
                    direction="positive",
                    description=f"High rainfall ({soil.rainfall:.0f} mm) supports water-intensive crops like {top_crop}.",
                )
            )
        elif soil.rainfall < 80:
            contributions.append(
                FeatureContribution(
                    feature="rainfall",
                    direction="negative",
                    description=f"Low rainfall ({soil.rainfall:.0f} mm) favors drought-tolerant crops such as {top_crop}.",
                )
            )

        if soil.ph < 6.0:
            contributions.append(
                FeatureContribution(
                    feature="ph",
                    direction="neutral",
                    description=f"Acidic soil (pH {soil.ph:.1f}) aligns with crops tolerant of lower pH including {top_crop}.",
                )
            )
        elif soil.ph > 7.0:
            contributions.append(
                FeatureContribution(
                    feature="ph",
                    direction="neutral",
                    description=f"Alkaline soil (pH {soil.ph:.1f}) matches alkaline-tolerant crop profiles like {top_crop}.",
                )
            )

        if soil.nitrogen > 80:
            contributions.append(
                FeatureContribution(
                    feature="nitrogen",
                    direction="positive",
                    description=f"High nitrogen ({soil.nitrogen:.0f}) supports {top_crop} which benefits from N-rich conditions.",
                )
            )

        if soil.humidity > 70:
            contributions.append(
                FeatureContribution(
                    feature="humidity",
                    direction="positive",
                    description=f"High humidity ({soil.humidity:.0f}%) is favorable for {top_crop} in humid climates.",
                )
            )

        if not contributions:
            for feat in ("temperature", "humidity", "ph"):
                val = row.get(feat if feat != "ph" else "ph", 0)
                contributions.append(
                    FeatureContribution(
                        feature=feat,
                        direction="neutral",
                        description=(
                            f"{FEATURE_LABELS.get(feat, feat)} at {val:.1f} contributes to "
                            f"overall suitability for {top_crop}."
                        ),
                    )
                )

        try:
            import shap

            clf = self.model.named_steps["clf"]
            scaler = self.model.named_steps["scaler"]
            X_scaled = scaler.transform(self._vectorize(soil))
            if hasattr(clf, "estimators_") or hasattr(clf, "tree_"):
                explainer = shap.TreeExplainer(clf)
                shap_values = explainer.shap_values(X_scaled)
                if isinstance(shap_values, list):
                    class_idx = classes.index(top_crop) if top_crop in classes else 0
                    sv = shap_values[class_idx][0]
                else:
                    sv = shap_values[0]
                top_feat_idx = int(np.argmax(np.abs(sv)))
                feat_name = self.feature_columns[top_feat_idx]
                direction = "positive" if sv[top_feat_idx] > 0 else "negative"
                contributions.insert(
                    0,
                    FeatureContribution(
                        feature=feat_name,
                        direction=direction,
                        description=(
                            f"Model indicates {FEATURE_LABELS.get(feat_name, feat_name)} "
                            f"is the strongest driver for predicting {top_crop}."
                        ),
                    ),
                )
        except Exception:
            pass

        return contributions[:5]

    def _build_explanation(
        self,
        soil: SoilInput,
        predictions: list[CropPredictionItem],
        contributions: list[FeatureContribution],
    ) -> str:
        top = predictions[0]
        factors = "; ".join(c.description for c in contributions[:3])
        return (
            f"Based on your soil and climate profile, {top.crop} is the best match "
            f"({top.confidence * 100:.1f}% confidence). Key factors: {factors}"
        )
