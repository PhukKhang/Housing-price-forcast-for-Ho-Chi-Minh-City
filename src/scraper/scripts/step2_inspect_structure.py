"""
BƯỚC 2: KHẢO SÁT CẤU TRÚC HTML VÀ CHẤM ĐIỂM SELECTOR

Ba phần:
  1. Đếm tần suất (tag, class) - tìm class lặp nhiều = card tin đăng.
  2. Chấm điểm từng selector đang khai báo trong cafeland_config.py:
     mỗi selector khớp bao nhiêu / tổng số card. Đây là phần quan trọng
     nhất - nó cho biết ngay selector nào chết.
  3. Leo lên thẻ cha từ div.info-real để xác nhận khung bao 1 tin.

CÁCH ĐỌC KẾT QUẢ PHẦN 2:
    26/26  -> selector đúng.
     0/26  -> selector chết, lấy class thật từ bảng tần suất ở Phần 1.

Cách chạy:
    python step2_inspect_structure.py
"""

from pathlib import Path
import sys
from collections import Counter

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cafeland_config import (
    DEBUG_HTML, CARD_SELECTOR, CARD_REQUIRED_CHILD, FIELD_SELECTORS,
    LINK_SELECTOR, UPDATE_TIME_SELECTOR, UYTIN_SELECTOR, VIP_SELECTOR,
)

with open(DEBUG_HTML, "r", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "lxml")

# Phần 1 
tags_with_class = [
    (t.name, " ".join(t.get("class", [])))
    for t in soup.find_all(True) if t.get("class")
]
print("30 (tag, class) xuất hiện nhiều nhất")
for (tag, cls), n in Counter(tags_with_class).most_common(30):
    print(f"{n:5d}  {tag}.{cls}")

# Phần 2 
cards = [c for c in soup.select(CARD_SELECTOR) if c.select_one(CARD_REQUIRED_CHILD)]
print(f"\nSố card tìm được: {len(cards)} "
      f"(selector '{CARD_SELECTOR}' + lọc '{CARD_REQUIRED_CHILD}') ==")

if not cards:
    print("Không có card nào. CARD_SELECTOR sai - xem bảng tần suất trên.")
    raise SystemExit(1)

print("\nChấm điểm selector trong cafeland_config.py")
to_check = dict(FIELD_SELECTORS)
to_check["listing_url"] = LINK_SELECTOR
to_check["posted_at"] = UPDATE_TIME_SELECTOR
to_check["is_uytin"] = UYTIN_SELECTOR
to_check["is_vip"] = VIP_SELECTOR

for field, sel in to_check.items():
    n = sum(1 for c in cards if c.select_one(sel))
    ratio = n / len(cards)
    mark = "OK  " if ratio >= 0.9 else ("MỘT PHẦN" if n else "CHẾT")
    print(f"  [{mark:8s}] {field:<14} {sel:<26} {n:3d}/{len(cards)}")

# Đối chiếu với các selector SAI của bản trước, để đưa vào báo cáo
print("\nĐối chiếu selector bản trước (đã chứng minh là sai)")
for wrong in ["div.reales-price", "div.reales-dientich", "div.reales-location"]:
    n = sum(1 for c in cards if c.select_one(wrong))
    print(f"  {wrong:<26} {n:3d}/{len(cards)}")

# Phần 3----------
print("\nLeo lên thẻ cha từ 'div.info-real'")
sample = soup.select_one("div.info-real")
if sample is None:
    print("Không thấy div.info-real - chọn class khác từ Phần 1.")
else:
    node = sample
    for level in range(6):
        node = node.parent
        if node is None:
            break
        cls = " ".join(node.get("class", [])) if node.get("class") else "-"
        print(f"  cấp {level}: {node.name}.{cls}")
    print("\nCấp có class lặp đúng bằng số tin chính là khung bao 1 tin đăng.")