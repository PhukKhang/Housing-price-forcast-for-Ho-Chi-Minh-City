import re
 
from bs4 import BeautifulSoup
 
from cafeland_config import (
    CARD_SELECTOR, CARD_REQUIRED_CHILD, FIELD_SELECTORS, LINK_SELECTOR,
    UPDATE_TIME_SELECTOR, UYTIN_SELECTOR, VIP_SELECTOR,
    CRITICAL_FIELDS, MIN_COVERAGE,
)
 
# id tin đăng nằm ở cuối URL: ...-3166889.html
ID_RE = re.compile(r"-(\d+)\.html?$")
 
 
def clean_text(el):
    """Text sạch của 1 phần tử. Dùng get_text("") chứ không phải get_text(" ") 
    vì diện tích có thể viết '537m<sup>2</sup>' — dấu cách sẽ biến nó thành '537m 2'.
    """
    if el is None:
        return None
    text = re.sub(r"\s+", " ", el.get_text("", strip=True)).strip()
    return text or None
 
 
def parse_listing_page(html, source_url):
    """Trích xuất tin đăng từ HTML 1 trang danh sách. Trả về list dict."""
    soup = BeautifulSoup(html, "lxml")
    cards = [
        c for c in soup.select(CARD_SELECTOR)
        if c.select_one(CARD_REQUIRED_CHILD)
    ]
 
    items = []
    for card in cards:
        row = {}
        for field, selector in FIELD_SELECTORS.items():
            row[field] = clean_text(card.select_one(selector))
 
        link_tag = card.select_one(LINK_SELECTOR)
        url = link_tag["href"] if link_tag and link_tag.has_attr("href") else None
        row["listing_url"] = url
 
        m = ID_RE.search(url) if url else None
        row["listing_id"] = m.group(1) if m else None
 
        # data-time="14-09-2026 17:10:38" chính xác hơn hẳn text "Hôm nay"
        t = card.select_one(UPDATE_TIME_SELECTOR)
        row["posted_at"] = (
            t.get("data-time") if t and t.has_attr("data-time") else clean_text(t)
        )
 
        row["is_uytin"] = card.select_one(UYTIN_SELECTOR) is not None
        row["is_vip"] = card.select_one(VIP_SELECTOR) is not None
        row["source_page"] = source_url
 
        if not row["listing_url"] or not row["title"]:
            continue
        items.append(row)
 
    return items
 
 
def coverage_report(items, verbose=True):
    """Đo tỉ lệ ô có dữ liệu từng cột. Trả về (dict, đạt hay không)."""
    if not items:
        if verbose:
            print("Không có tin nào để đo độ phủ.")
        return {}, False
 
    coverage = {}
    for field in items[0]:
        if field in ("source_page", "is_uytin", "is_vip"):
            continue
        filled = sum(1 for it in items if str(it.get(field) or "").strip())
        coverage[field] = filled / len(items)
 
    failed = [f for f in CRITICAL_FIELDS if coverage.get(f, 0) < MIN_COVERAGE]
 
    if verbose:
        print(f"\nĐộ phủ dữ liệu ({len(items)} tin)")
        for field, ratio in sorted(coverage.items(), key=lambda x: x[1]):
            mark = "OK  " if ratio >= MIN_COVERAGE else "Thấp"
            star = " *" if field in CRITICAL_FIELDS else ""
            print(f"  [{mark}] {field:<14} {ratio:6.1%}{star}")
        print("  (* = cột bắt buộc)")
        if failed:
            print(f"\nCột hỏng: {', '.join(failed)} - selector chưa khớp.")
            print("Chạy lại Bước 2 để tìm class đúng.")
        else:
            print("\nĐạt. Có thể sang bước tiếp theo.")
 
    return coverage, not failed