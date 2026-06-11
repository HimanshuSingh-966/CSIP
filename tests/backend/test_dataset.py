import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "datasets" / "raw" / "Crop_recommendation.csv"


def test_dataset_exists_and_validates():
    assert DATASET.exists(), "Run scripts/download_dataset.py first"
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_dataset.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr or result.stdout
    assert "2200 rows" in result.stdout
