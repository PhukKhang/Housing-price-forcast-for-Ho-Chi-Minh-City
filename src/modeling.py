"""Reusable modeling, preprocessing, and evaluation utilities for CafeLand price prediction."""

from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

TARGET = "price_billion"
LEAKAGE_COLUMNS = {"price_per_m2", "price_per_m2_million", "price_segment", "location_code"}
NON_MODEL_COLUMNS = {
    "listing_id",
    "title",
    "description",
    "listing_url",
    "source_page",
    "price_text",
    "area_text",
    "posted_at",
}


def prepare_modeling_dataset(
    df: pd.DataFrame,
    target: str = TARGET,
) -> tuple[pd.DataFrame, pd.Series, list[str], list[str], str | None]:
    """Filter valid targets, select leakage-free features, and classify feature types."""
    if target not in df.columns:
        raise KeyError(f"Không tìm thấy target: {target}")

    model_df = df.copy()
    model_df[target] = pd.to_numeric(model_df[target], errors="coerce")
    invalid_target = model_df[target].isna() | (model_df[target] <= 0)
    model_df = model_df.loc[~invalid_target].copy()

    property_type_cols = sorted([c for c in model_df.columns if c.startswith("property_type_")])
    area_group_cols = sorted([c for c in model_df.columns if c.startswith("area_group_")])

    preferred_features = [
        "area_m2",
        "bedrooms",
        "toilets",
        "floors",
        "frontage_m",
        "location",
        "province",
        "legal_status",
        "is_uytin",
        "is_vip",
        "is_negotiable",
        "is_car_alley",
        "is_alley",
        "is_corner",
        "has_furniture",
        "is_cashflow",
        "is_agricultural_land",
        "has_bedrooms",
        "has_floors",
        "has_frontage",
        "has_legal",
        *(property_type_cols if property_type_cols else ["property_type"]),
        *area_group_cols,
        "text_full",
    ]

    features = [
        column
        for column in preferred_features
        if column in model_df.columns
        and column not in LEAKAGE_COLUMNS
        and column not in NON_MODEL_COLUMNS
        and column != target
    ]

    if not features:
        raise ValueError("Không tìm thấy feature phù hợp trong dữ liệu đầu vào.")

    X = model_df[features].copy()
    if "text_full" in X.columns:
        X["text_full"] = X["text_full"].fillna("").astype(str)
    y = model_df[target].copy()

    text_feature = "text_full" if "text_full" in X.columns else None
    numeric_features = X.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical_features = [
        column
        for column in X.select_dtypes(include=["object", "category", "string"]).columns
        if column != text_feature
    ]

    all_missing = [column for column in X.columns if X[column].isna().all()]
    if all_missing:
        raise ValueError(f"Có feature hoàn toàn thiếu dữ liệu: {all_missing}")

    return X, y, numeric_features, categorical_features, text_feature


def _build_preprocessor(
    numeric_features: Iterable[str],
    categorical_features: Iterable[str],
    text_feature: str | None = None,
    scale_numeric: bool = False,
) -> ColumnTransformer:
    num_steps: list[tuple[str, object]] = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        num_steps.append(("scaler", StandardScaler()))

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="constant", fill_value="không rõ")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    transformers: list[tuple[str, object, object]] = [
        ("num", Pipeline(steps=num_steps), list(numeric_features)),
        ("cat", categorical_pipeline, list(categorical_features)),
    ]

    if text_feature is not None:
        text_steps: list[tuple[str, object]] = [
            ("tfidf", TfidfVectorizer(max_features=400, ngram_range=(1, 2), min_df=3)),
            ("svd", TruncatedSVD(n_components=25, random_state=42)),
        ]
        if scale_numeric:
            text_steps.append(("scaler", StandardScaler()))
        transformers.append(("text", Pipeline(steps=text_steps), text_feature))

    return ColumnTransformer(transformers=transformers, remainder="drop")


def build_tree_preprocessor(
    numeric_features: Iterable[str],
    categorical_features: Iterable[str],
    text_feature: str | None = None,
) -> ColumnTransformer:
    """Preprocessor for Random Forest and XGBoost."""
    return _build_preprocessor(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
        text_feature=text_feature,
        scale_numeric=False,
    )


def build_linear_preprocessor(
    numeric_features: Iterable[str],
    categorical_features: Iterable[str],
    text_feature: str | None = None,
) -> ColumnTransformer:
    """Preprocessor with StandardScaler for Linear Regression."""
    return _build_preprocessor(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
        text_feature=text_feature,
        scale_numeric=True,
    )


def build_models(
    numeric_features: Iterable[str],
    categorical_features: Iterable[str],
    text_feature: str | None = None,
    random_state: int = 42,
) -> dict[str, Pipeline]:
    """Build Linear Regression, Random Forest, and XGBoost pipelines."""
    return {
        "Linear Regression": Pipeline(
            steps=[
                (
                    "preprocessor",
                    build_linear_preprocessor(numeric_features, categorical_features, text_feature),
                ),
                ("model", LinearRegression()),
            ]
        ),
        "Random Forest": Pipeline(
            steps=[
                (
                    "preprocessor",
                    build_tree_preprocessor(numeric_features, categorical_features, text_feature),
                ),
                (
                    "model",
                    RandomForestRegressor(n_estimators=300, random_state=random_state, n_jobs=-1),
                ),
            ]
        ),
        "XGBoost": Pipeline(
            steps=[
                (
                    "preprocessor",
                    build_tree_preprocessor(numeric_features, categorical_features, text_feature),
                ),
                (
                    "model",
                    XGBRegressor(
                        n_estimators=300,
                        learning_rate=0.05,
                        max_depth=6,
                        random_state=random_state,
                        n_jobs=-1,
                        objective="reg:squarederror",
                    ),
                ),
            ]
        ),
    }


def evaluate_regression(y_true, y_pred) -> dict[str, float]:
    """Compute R2, MAE, and RMSE for regression predictions."""
    return {
        "R2": float(r2_score(y_true, y_pred)),
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "RMSE": float(mean_squared_error(y_true, y_pred) ** 0.5),
    }


def run_cross_validation(
    models: dict[str, Pipeline],
    X_train: pd.DataFrame,
    y_train: pd.Series,
    cv: int = 5,
) -> pd.DataFrame:
    """Run k-fold cross-validation across all candidate models."""
    cv_rows = []
    for model_name, model in models.items():
        cv_result = cross_validate(
            model,
            X_train,
            y_train,
            cv=cv,
            scoring={
                "R2": "r2",
                "MAE": "neg_mean_absolute_error",
                "MSE": "neg_mean_squared_error",
            },
            n_jobs=-1,
        )
        cv_rows.append(
            {
                "Model": model_name,
                "CV R² mean": float(cv_result["test_R2"].mean()),
                "CV R² std": float(cv_result["test_R2"].std()),
                "CV MAE mean": float(-cv_result["test_MAE"].mean()),
                "CV MAE std": float(cv_result["test_MAE"].std()),
                "CV RMSE mean": float(np.sqrt(-cv_result["test_MSE"]).mean()),
                "CV RMSE std": float(np.sqrt(-cv_result["test_MSE"]).std()),
            }
        )
    return pd.DataFrame(cv_rows)
