"""
CẤU HÌNH DÙNG CHUNG - CafeLand, bài toán dự đoán giá nhà TP.HCM

SELECTOR DƯỚI ĐÂY ĐÃ ĐƯỢC XÁC MINH trên debug_page.html thật
(trang /nha-dat-ban-tai-tp-ho-chi-minh/, 26 card), không phải phỏng đoán:

    div.row-item          26/26   khung bao 1 tin (lọc thêm bằng a.realTitle)
    a.realTitle           26/26   tiêu đề + link
    span.reales-price     26/26   giá
    span.reales-area      26/26   diện tích
    div.info-location     26/26   vị trí
    div.reales-preview    26/26   mô tả ngắn
    div.reals-update-time 26/26   thời gian (có attr data-time chính xác tới giây)
    a.member-name         26/26   người đăng
    div.reals-uytin       25/26   nhãn "Uy tín"
    div.reals-typevip     16/26   nhãn VIP
"""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
INTERIM_DIR = DATA_DIR / "interim"

for directory in (RAW_DIR, PROCESSED_DIR, INTERIM_DIR):
    directory.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://nhadat.cafeland.vn/nha-dat-ban-tai-tp-ho-chi-minh/"
SITE_ROOT = "https://nhadat.cafeland.vn"

# Xác minh từ debug_page.html: link phân trang là .../page-2/, .../page-3/
PAGE_URL_PATTERN = "{base_url}page-{page_num}/"

DEBUG_HTML = str(INTERIM_DIR / "debug_page.html")
SEEDS_FILE = str(INTERIM_DIR / "seeds.txt")
ROBOTS_SNAPSHOT = str(INTERIM_DIR / "robots_snapshot.txt")
RAW_CSV = str(RAW_DIR / "cafeland_raw.csv")
CLEAN_CSV = str(PROCESSED_DIR / "cafeland_cleaned.csv")

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

# Selector
CARD_SELECTOR = "div.row-item"
CARD_REQUIRED_CHILD = "a.realTitle"

FIELD_SELECTORS = {
    "title": "a.realTitle",
    "price_text": "span.reales-price",
    "area_text": "span.reales-area",
    "location": "div.info-location",
    "description": "div.reales-preview",
    "poster_name": "a.member-name",
}

LINK_SELECTOR = "a.realTitle"
UPDATE_TIME_SELECTOR = "div.reals-update-time"
UYTIN_SELECTOR = "div.reals-uytin"
VIP_SELECTOR = "div.reals-typevip"

# Cột CSV thô
FIELDNAMES = [
    "listing_id", "title", "price_text", "area_text", "location",
    "description", "posted_at", "poster_name", "is_uytin", "is_vip",
    "listing_url", "source_page",
]

# Cột bắt buộc phải có dữ liệu, nếu không thì bộ dữ liệu vô dụng
CRITICAL_FIELDS = ["title", "price_text", "area_text", "location", "listing_url"]
MIN_COVERAGE = 0.90

MAX_ROWS_PER_SEED = 60

# Tham số cào (Bước 6)
MAX_PAGES_PER_SEED = 10
DELAY_RANGE = (2.0, 4.0)
PAGE_WAIT_MS = 6000
