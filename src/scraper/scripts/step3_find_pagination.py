"""
BƯỚC 3: TÌM QUY LUẬT PHÂN TRANG

Cách chạy:
    python step3_find_pagination.py
"""
from pathlib import Path
import sys
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cafeland_config import DEBUG_HTML, BASE_URL, SITE_ROOT, PAGE_URL_PATTERN

with open(DEBUG_HTML, "r", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "lxml")

print("Link nghi là phân trang")
found = []
for a in soup.find_all("a", href=True):
    href, text = a["href"], a.get_text(strip=True)
    if ("page" in href.lower() or text.isdigit()
            or text in ["»", "›", ">", "Sau", "Cuối", "Tiếp"]):
        full = urljoin(SITE_ROOT, href)
        found.append(full)
        print(f"  {text!r:>8} -> {full}")

if not found:
    print("Không tìm thấy link phân trang nào.")
    print("1) debug_page.html có đúng là Trang danh sách không?")
    print("2) Khối phân trang ở cuối trang - Bước 1 đã cuộn xuống chưa?")
else:
    RULES = [
        (r"page-(\d+)/?$",  "{base_url}page-{page_num}/"),
        (r"[?&]page=(\d+)", "{base_url}?page={page_num}"),
        (r"trang-(\d+)/?$", "{base_url}trang-{page_num}/"),
        (r"/p(\d+)/?$",     "{base_url}p{page_num}/"),
    ]
    print("\nPattern suy ra")
    for href in found:
        matched = next((p for rx, p in RULES if re.search(rx, href)), None)
        if matched:
            print(f'    PAGE_URL_PATTERN = "{matched}"   (suy từ {href})')
            break
    else:
        print("Không khớp pattern quen thuộc - tự viết vào cafeland_config.py.")

    print("\nURL Bước 6 sẽ sinh ra (đối chiếu bằng mắt)")
    for n in (1, 2, 3):
        url = BASE_URL if n == 1 else PAGE_URL_PATTERN.format(
            base_url=BASE_URL, page_num=n)
        print(f"    trang {n}: {url}")