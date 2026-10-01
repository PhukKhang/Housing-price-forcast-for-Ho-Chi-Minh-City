"""
BƯỚC 4: TEST HÀM PARSE TRÊN 1 TRANG MẪU

Chạy parse_listing_page() trên debug_page.html để chắc selector đúng
Trước khi cào hàng trăm trang.

Cách chạy:
    python step4_test_parse.py
"""
from pathlib import Path
import sys
import json

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cafeland_config import DEBUG_HTML, BASE_URL
from cafeland_parser import parse_listing_page, coverage_report
from cafeland_features import build_row

with open(DEBUG_HTML, "r", encoding="utf-8") as f:
    html = f.read()

items = parse_listing_page(html, BASE_URL)
print("Số tin lấy được:", len(items))

if not items:
    print("\nKhông lấy được tin nào. Chạy lại Bước 2 - CARD_SELECTOR sai.")
    raise SystemExit(1)

print("\nTin đầu tiên (thô)")
print(json.dumps(items[0], ensure_ascii=False, indent=2))

coverage, ok = coverage_report(items)

# Thử làm sạch: text có chuyển được thành số không? 
rows = [build_row(r) for r in items]

print("\n== Thử chuyển text thành số (10 tin đầu) ==")
print(f"  {'price_text':<18} {'-> VND':>16}   {'area_text':<10} {'-> m2':>8}   ward")
for r in rows[:10]:
    print(f"  {str(r['price_text']):<18} {str(r['price_vnd']):>16}   "
          f"{str(r['area_text']):<10} {str(r['area_m2']):>8}   {r['ward']}")

print("\nĐộ phủ đặc trưng sau khi làm sạch")
feats = ["price_vnd", "area_m2", "price_per_m2", "ward", "property_type",
         "bedrooms", "toilets", "floors", "frontage_m", "legal_status"]
for f in feats:
    n = sum(1 for r in rows if r.get(f) not in (None, ""))
    print(f"  {f:<16} {n:3d}/{len(rows)}  {n / len(rows):6.1%}")

n_nego = sum(1 for r in rows if r["is_negotiable"])
print(f"\nTin ghi 'Thương lượng' (không có giá số): {n_nego}/{len(rows)}")

print("\n" + ("=> ĐẠT, sang Bước 5." if ok else
             "=> CHƯA ĐẠT, sửa selector trong cafeland_config.py."))