from pathlib import Path

import pandas as pd

from .config import (
    CLEANED_PATH,
    FEATURES_PATH,
    RAW_PATH,
    STANDARDIZED_PARQUET_PATH,
    STANDARDIZED_PATH,
)


def load_raw(path: Path = RAW_PATH) -> pd.DataFrame:
    """Load the untouched source CSV."""
    return pd.read_csv(path)


def load_standardized(path: Path = STANDARDIZED_PATH) -> pd.DataFrame:
    """Load the standardized CSV dataset produced in step02."""
    return pd.read_csv(path)


def load_parquet(path: Path = STANDARDIZED_PARQUET_PATH) -> pd.DataFrame:
    """Load a Parquet dataset (defaults to standardized Parquet)."""
    return pd.read_parquet(path, engine="pyarrow")


def save_standardized(data: pd.DataFrame, path: Path = STANDARDIZED_PATH) -> None:
    """Save the standardized dataset to CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path, index=False, encoding="utf-8-sig")


def save_parquet(data: pd.DataFrame, path: Path = STANDARDIZED_PARQUET_PATH) -> None:
    """Save a DataFrame to Parquet using pyarrow."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_parquet(path, index=False, engine="pyarrow")


def save_cleaned(data: pd.DataFrame, path: Path = CLEANED_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path, index=False, encoding="utf-8-sig")


def save_features(data: pd.DataFrame, path: Path = FEATURES_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path, index=False, encoding="utf-8-sig")