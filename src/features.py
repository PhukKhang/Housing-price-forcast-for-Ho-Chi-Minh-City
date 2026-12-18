import pandas as pd


def build_features(cleaned: pd.DataFrame) -> pd.DataFrame:
    """Build modeling and EDA features while preserving standardized text/structural attributes."""
    result = cleaned.copy()
    result["price_per_m2"] = (result["price_billion"] * 1_000_000_000 / result["area_m2"].replace(0, pd.NA)).round(0)
    result["price_segment"] = pd.qcut(result["price_billion"], q=3, labels=["Thấp", "Trung bình", "Cao"], duplicates="drop")
    result["location_code"] = result["location"].astype("category").cat.codes
    if "property_type" in result.columns:
        result["property_type"] = result["property_type"].fillna("khác")
    categorical = [column for column in ["property_type", "area_group"] if column in result]
    result = pd.get_dummies(result, columns=categorical, prefix=categorical, dtype=int)
    return result
