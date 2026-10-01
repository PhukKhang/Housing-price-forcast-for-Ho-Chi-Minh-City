import re
from typing import Iterable

import numpy as np
import pandas as pd

from .config import IQR_MULTIPLIER, PRICE_COLUMN, AREA_COLUMN


def parse_price_billion(value) -> float:
    if pd.isna(value):
        return np.nan
    text = str(value).lower().replace(",", ".")
    if "thương lượng" in text:
        return np.nan
    billion = re.search(r"(\d+(?:\.\d+)?)\s*tỷ", text)
    million = re.search(r"(\d+(?:\.\d+)?)\s*(?:triệu|tr)", text)
    result = float(billion.group(1)) if billion else 0.0
    if million:
        result += float(million.group(1)) / 1000
    return result if billion or million else np.nan


def parse_area_m2(value) -> float:
    if pd.isna(value):
        return np.nan
    match = re.search(r"\d+(?:[.,]\d+)?", str(value))
    return float(match.group(0).replace(",", ".")) if match else np.nan


def add_parsed_columns(data: pd.DataFrame) -> pd.DataFrame:
    result = data.copy()
    result[PRICE_COLUMN] = result["price_text"].apply(parse_price_billion)
    result[AREA_COLUMN] = result["area_text"].apply(parse_area_m2)
    result["posted_at"] = pd.to_datetime(result["posted_at"], dayfirst=True, errors="coerce")
    result["location"] = result["location"].fillna("Không rõ").astype(str).str.strip()
    result["area_group"] = np.select(
        [result[AREA_COLUMN].lt(60), result[AREA_COLUMN].between(60, 120, inclusive="both"), result[AREA_COLUMN].gt(120)],
        ["Nhỏ (<60 m2)", "Trung bình (60-120 m2)", "Lớn (>120 m2)"],
        default="Không rõ",
    )
    result["property_type"] = result["title"].fillna("").str.lower().map(
        lambda text: "Đất" if "đất" in text else "Căn hộ" if any(word in text for word in ["căn hộ", "chung cư", "apartment"]) else "Nhà" if "nhà" in text else "Khác"
    )
    return result


def fill_missing_by_group(data: pd.DataFrame, numeric: Iterable[str] = (PRICE_COLUMN, AREA_COLUMN)) -> pd.DataFrame:
    result = data.copy()
    for column in numeric:
        result[column] = result[column].fillna(result.groupby("property_type")[column].transform("median"))
        result[column] = result[column].fillna(result[column].median())
    for column in ["location", "property_type"]:
        result[column] = result[column].fillna("Không rõ")
    result["is_uytin"] = result["is_uytin"].fillna(False).astype(bool)
    result["is_vip"] = result["is_vip"].fillna(False).astype(bool)
    return result


def iqr_outlier_mask(data: pd.DataFrame, column: str, multiplier: float = IQR_MULTIPLIER) -> pd.Series:
    series = data[column].dropna()
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (data[column] < q1 - multiplier * iqr) | (data[column] > q3 + multiplier * iqr)


def winsorize_iqr(data: pd.DataFrame, columns: Iterable[str] = (PRICE_COLUMN, AREA_COLUMN)) -> tuple[pd.DataFrame, dict]:
    result = data.copy()
    counts = {}
    for column in columns:
        series = result[column].dropna()
        q1, q3 = series.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - IQR_MULTIPLIER * iqr, q3 + IQR_MULTIPLIER * iqr
        counts[column] = int(((result[column] < lower) | (result[column] > upper)).sum())
        result[column] = result[column].clip(lower, upper)
    return result, counts


def clean_data(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    result = add_parsed_columns(raw)
    missing_before = result[[PRICE_COLUMN, AREA_COLUMN]].isna().sum().to_dict()
    result = fill_missing_by_group(result)
    result, outliers = winsorize_iqr(result)
    result = result.drop_duplicates(subset="listing_id").reset_index(drop=True)
    result = result.drop(columns=["poster_name"], errors="ignore")
    return result, {"missing_before": missing_before, "outliers_winsorized": outliers, "rows_after": len(result)}