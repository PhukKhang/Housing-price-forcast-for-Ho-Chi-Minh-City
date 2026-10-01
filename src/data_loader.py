from pathlib import Path

import pandas as pd

from .config import CLEANED_PATH, FEATURES_PATH, RAW_PATH


def load_raw(path: Path = RAW_PATH) -> pd.DataFrame:
    """Load the untouched source CSV."""
    return pd.read_csv(path)


def save_cleaned(data: pd.DataFrame, path: Path = CLEANED_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path, index=False, encoding="utf-8-sig")


def save_features(data: pd.DataFrame, path: Path = FEATURES_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path, index=False, encoding="utf-8-sig")