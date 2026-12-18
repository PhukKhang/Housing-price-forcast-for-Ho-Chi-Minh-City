import re
from typing import Iterable

import numpy as np
import pandas as pd

from .config import AREA_COLUMN, IQR_MULTIPLIER, PRICE_COLUMN
from .scraper.cafeland_features import (
    _norm,
    extract_text_features,
    parse_area,
    parse_location,
    parse_price,
)

EXTRA_FLAG_KEYWORDS = {
    "is_car_alley": ["hẻm xe hơi", "hxh", "hẻm ô tô", "hẻm oto", "ô tô đỗ", "xe hơi vào", "xe hơi tránh"],
    "is_alley": ["hẻm", "ngõ"],
    "is_corner": ["2 mặt tiền", "hai mặt tiền", "căn góc", "lô góc", "góc 2mt"],
    "has_furniture": ["full nội thất", "nội thất cao cấp", "tặng nội thất", "đầy đủ nội thất"],
    "is_cashflow": ["dòng tiền", "cho thuê", "phòng trọ", "căn hộ dịch vụ", "chdv", "thu nhập"],
    "is_agricultural_land": ["đất nông nghiệp", "đất vườn", "cây lâu năm", "đất trồng", "đất lúa"],
}


def parse_price_billion(value) -> float:
    """Parse a raw price string into billion VND (returns NaN when missing/negotiable)."""
    parsed = parse_price(None if pd.isna(value) else str(value))
    vnd = parsed.get("price_vnd")
    return float(vnd) / 1_000_000_000 if vnd is not None else np.nan


def parse_area_m2(value) -> float:
    """Parse a raw area string into square meters."""
    if pd.isna(value):
        return np.nan
    val = parse_area(str(value))
    if val is not None:
        return float(val)
    match = re.search(r"\d+(?:[.,]\d+)?", str(value))
    return float(match.group(0).replace(",", ".")) if match else np.nan


def extract_extra_flags(title, description) -> dict[str, int]:
    """Extract binary context flags (alley, corner, furniture, cashflow, agricultural land)."""
    text = _norm(f"{title or ''} . {description or ''}")
    return {flag: int(any(k in text for k in keywords)) for flag, keywords in EXTRA_FLAG_KEYWORDS.items()}


def add_parsed_columns(data: pd.DataFrame) -> pd.DataFrame:
    """Standardize price, area, location, detailed property attributes, and text flags."""
    result = data.copy()

    if PRICE_COLUMN not in result.columns:
        parsed_prices = result["price_text"].apply(
            lambda v: parse_price(None if pd.isna(v) else str(v))
        )
        result[PRICE_COLUMN] = parsed_prices.map(
            lambda p: float(p["price_vnd"]) / 1_000_000_000 if p["price_vnd"] is not None else np.nan
        )
        result["is_negotiable"] = parsed_prices.map(lambda p: bool(p["is_negotiable"]))
        price_is_per_m2 = parsed_prices.map(lambda p: bool(p["price_is_per_m2"]))
    else:
        result[PRICE_COLUMN] = pd.to_numeric(result[PRICE_COLUMN], errors="coerce")
        if "is_negotiable" not in result.columns:
            result["is_negotiable"] = False
        price_is_per_m2 = pd.Series(False, index=result.index)

    if AREA_COLUMN not in result.columns:
        result[AREA_COLUMN] = result["area_text"].apply(parse_area_m2)
    else:
        result[AREA_COLUMN] = pd.to_numeric(result[AREA_COLUMN], errors="coerce")

    mask_per_m2 = price_is_per_m2 & result[PRICE_COLUMN].notna() & result[AREA_COLUMN].notna()
    if mask_per_m2.any():
        result.loc[mask_per_m2, PRICE_COLUMN] = (
            result.loc[mask_per_m2, PRICE_COLUMN] * result.loc[mask_per_m2, AREA_COLUMN]
        )

    result["posted_at"] = pd.to_datetime(result["posted_at"], format="mixed", dayfirst=True, errors="coerce")
    result["location"] = result["location"].fillna("Không rõ").astype(str).str.strip()

    if "ward" not in result.columns or "province" not in result.columns:
        locs = result["location"].apply(lambda loc: parse_location(None if loc == "Không rõ" else loc))
        result["ward"] = locs.map(lambda item: item[0] or "Không rõ")
        result["province"] = locs.map(lambda item: item[1] or "Không rõ")
    else:
        result["ward"] = result["ward"].fillna("Không rõ").astype(str).str.strip()
        result["province"] = result["province"].fillna("Không rõ").astype(str).str.strip()

    result["area_group"] = np.select(
        [
            result[AREA_COLUMN].lt(60),
            result[AREA_COLUMN].between(60, 120, inclusive="both"),
            result[AREA_COLUMN].gt(120),
        ],
        ["Nhỏ (<60 m2)", "Trung bình (60-120 m2)", "Lớn (>120 m2)"],
        default="Không rõ",
    )

    descriptions = result["description"].fillna("") if "description" in result.columns else pd.Series("", index=result.index)
    titles = result["title"].fillna("") if "title" in result.columns else pd.Series("", index=result.index)

    needed_text_cols = {"property_type", "bedrooms", "toilets", "floors", "frontage_m", "legal_status"}
    if not needed_text_cols.issubset(result.columns):
        extracted = pd.DataFrame(
            [extract_text_features(t, d) for t, d in zip(titles, descriptions)],
            index=result.index,
        )
        for col in needed_text_cols:
            if col not in result.columns:
                result[col] = extracted[col]

    result["property_type"] = result["property_type"].fillna("khác").astype(str).str.strip()

    if not set(EXTRA_FLAG_KEYWORDS).issubset(result.columns):
        extra_df = pd.DataFrame(
            [extract_extra_flags(t, d) for t, d in zip(titles, descriptions)],
            index=result.index,
        )
        for col in EXTRA_FLAG_KEYWORDS:
            if col not in result.columns:
                result[col] = extra_df[col]

    if "text_full" not in result.columns:
        result["text_full"] = (titles.astype(str) + " " + descriptions.astype(str)).str.strip()
    else:
        result["text_full"] = result["text_full"].fillna("").astype(str).str.strip()

    # Preserve missingness signal before any model-side imputation
    result["has_bedrooms"] = result["bedrooms"].notna().astype(int)
    result["has_floors"] = result["floors"].notna().astype(int)
    result["has_frontage"] = result["frontage_m"].notna().astype(int)
    result["has_legal"] = result["legal_status"].notna().astype(int)

    return result


def fill_missing_by_group(data: pd.DataFrame, numeric: Iterable[str] = (PRICE_COLUMN, AREA_COLUMN)) -> pd.DataFrame:
    """Impute EDA numeric targets by property_type median; leave structural fields NaN for model pipeline."""
    result = data.copy()
    for column in numeric:
        result[column] = result[column].fillna(result.groupby("property_type")[column].transform("median"))
        result[column] = result[column].fillna(result[column].median())
    for column in ["location", "ward", "province", "property_type"]:
        if column in result.columns:
            result[column] = result[column].fillna("Không rõ")
    for bool_col in ["is_uytin", "is_vip", "is_negotiable"]:
        if bool_col in result.columns:
            result[bool_col] = result[bool_col].fillna(False).astype(bool)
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


SPAM_TITLE_PATTERN = r"^(test|demo|abc|123|xxx|tin thử|bài đăng thử)$"
FILTER_REASON_MAP = {
    "is_duplicate": "duplicate_listing_id",
    "is_missing_required": "missing_required_field",
    "is_invalid_numeric": "invalid_numeric",
    "is_spam": "spam_or_placeholder",
    "is_unusable_numeric": "missing_price_or_area",
    "is_price_outlier": "price_per_m2_outlier",
}


def clean_filtered_data(
    raw: pd.DataFrame,
    iqr_multiplier: float = IQR_MULTIPLIER,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Strict cleaning branch: flag duplicates/spam/missing/log-IQR outliers and drop them."""
    df = raw.copy()
    if PRICE_COLUMN in df.columns:
        df[PRICE_COLUMN] = pd.to_numeric(df[PRICE_COLUMN], errors="coerce")
    else:
        df[PRICE_COLUMN] = df["price_text"].apply(parse_price_billion)

    if AREA_COLUMN in df.columns:
        df[AREA_COLUMN] = pd.to_numeric(df[AREA_COLUMN], errors="coerce")
    else:
        df[AREA_COLUMN] = df["area_text"].apply(parse_area_m2)

    df["posted_at"] = pd.to_datetime(df["posted_at"], format="mixed", dayfirst=True, errors="coerce")
    df["title_clean"] = df["title"].fillna("").astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    if "description" in df.columns:
        df["description_clean"] = (
            df["description"].fillna("").astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
        )
    else:
        df["description_clean"] = ""

    if "text_full" not in df.columns:
        df["text_full"] = (df["title_clean"] + " " + df["description_clean"]).str.strip()

    for col, flag in [
        ("bedrooms", "has_bedrooms"),
        ("floors", "has_floors"),
        ("frontage_m", "has_frontage"),
        ("legal_status", "has_legal"),
    ]:
        if col in df.columns:
            df[flag] = df[col].notna().astype(int)

    if "property_type" in df.columns:
        df["property_type"] = df["property_type"].fillna("khác")

    df["is_duplicate"] = df["listing_id"].duplicated(keep="first")
    df["is_missing_required"] = df[["listing_id", "title", "location", "listing_url"]].isna().any(axis=1)
    df["is_invalid_numeric"] = (
        df[PRICE_COLUMN].notna() & (df[PRICE_COLUMN] <= 0)
    ) | (df[AREA_COLUMN].notna() & (df[AREA_COLUMN] <= 0))
    df["is_spam"] = (df["title_clean"].str.len() < 10) | df["title_clean"].str.fullmatch(
        SPAM_TITLE_PATTERN, case=False, na=False
    )
    df["is_unusable_numeric"] = df[[PRICE_COLUMN, AREA_COLUMN]].isna().any(axis=1)

    df["price_per_m2"] = df[PRICE_COLUMN] * 1_000_000_000 / df[AREA_COLUMN].replace(0, np.nan)
    valid_ppm = df["price_per_m2"].notna() & np.isfinite(df["price_per_m2"]) & (df["price_per_m2"] > 0)
    log_ppm = np.log1p(df.loc[valid_ppm, "price_per_m2"])
    q1, q3 = log_ppm.quantile([0.25, 0.75])
    iqr = q3 - q1
    lower_log, upper_log = float(q1 - iqr_multiplier * iqr), float(q3 + iqr_multiplier * iqr)
    df["is_price_outlier"] = False
    df.loc[valid_ppm, "is_price_outlier"] = (log_ppm < lower_log) | (log_ppm > upper_log)

    df["remove_reason"] = ""
    for flag, reason in FILTER_REASON_MAP.items():
        df.loc[(df["remove_reason"] == "") & df[flag], "remove_reason"] = reason

    drop_columns = list(FILTER_REASON_MAP.keys()) + [
        "remove_reason",
        "title_clean",
        "description_clean",
        "poster_name",
    ]
    cleaned = df[df["remove_reason"] == ""].drop(columns=drop_columns, errors="ignore").copy()
    report = (
        df["remove_reason"]
        .replace("", "kept")
        .value_counts()
        .rename_axis("reason")
        .reset_index(name="rows")
    )
    stats = {
        "lower_log": lower_log,
        "upper_log": upper_log,
        "outliers_flagged": int(df["is_price_outlier"].sum()),
        "rows_after": len(cleaned),
    }
    return cleaned, report, df, stats
