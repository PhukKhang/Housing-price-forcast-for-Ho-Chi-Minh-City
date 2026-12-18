from pathlib import Path

# Thư mục gốc của đồ án Final Project
PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_PATH                  = PROJECT_ROOT / "data" / "raw"       / "cafeland_raw.csv"
STANDARDIZED_PATH         = PROJECT_ROOT / "data" / "processed" / "cafeland_standardized.csv"
STANDARDIZED_PARQUET_PATH = PROJECT_ROOT / "data" / "processed" / "cafeland_standardized.parquet"
CLEANED_PATH              = PROJECT_ROOT / "data" / "processed" / "cafeland_cleaned.csv"
CLEANED_FILTERED_PATH     = PROJECT_ROOT / "data" / "processed" / "cafeland_cleaned_filtered.csv"
FEATURES_PATH             = PROJECT_ROOT / "data" / "processed" / "cafeland_features.csv"
REPORTS_DIR               = PROJECT_ROOT / "reports"
CLEANING_REPORT_PATH      = REPORTS_DIR / "cleaning_report.csv"

PRICE_COLUMN      = "price_billion"
AREA_COLUMN       = "area_m2"
GROUP_COLUMN      = "area_group"
IQR_MULTIPLIER    = 1.5
ZSCORE_THRESHOLD  = 3.0
FIGURE_SIZE       = (10, 6)
COLOR_PALETTE     = "Set2"
FONT_FAMILY       = "DejaVu Sans"
