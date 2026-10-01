"""
BƯỚC 5: THU THẬP DANH SÁCH URL SEED

CafeLand có sẵn URL danh sách riêng cho từng phường/xã, dạng:
    /nha-dat-ban-tai-<slug>-tp-ho-chi-minh/
Script này chỉ đọc file HTML đã lưu, không request thêm.

Cách chạy:
    python step5_collect_seeds.py
"""
from pathlib import Path
import sys
import asyncio
import random
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cafeland_config import DEBUG_HTML, SITE_ROOT, BASE_URL, SEEDS_FILE, USER_AGENT

args = sys.argv[1:]
CROSS = "--cross" in args
VERIFY_N = 0
if "--verify" in args:
    i = args.index("--verify")
    VERIFY_N = int(args[i + 1]) if i + 1 < len(args) else 6

WARD_RE = re.compile(r"/nha-dat-ban-tai-([a-z0-9-]+)-tp-ho-chi-minh/$")
TYPE_RE = re.compile(r"/nha-dat-ban/(ban-[a-z0-9-]+?)(?:-tai-[a-z0-9-]+)?/$")


def collect():
    with open(DEBUG_HTML, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "lxml")

    wards, types = set(), set()
    for a in soup.find_all("a", href=True):
        url = urljoin(SITE_ROOT, a["href"])
        m = WARD_RE.search(url)
        if m:
            wards.add(m.group(1))
            continue
        m = TYPE_RE.search(url)
        if m:
            types.add(m.group(1))

    return sorted(wards), sorted(types)


async def verify(sample):
    from playwright.async_api import async_playwright

    print(f"\n== Kiểm tra {len(sample)} URL mẫu ==")
    alive = 0
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page(user_agent=USER_AGENT, locale="vi-VN",
                                      viewport={"width": 1366, "height": 900})
        for url in sample:
            try:
                await page.goto(url, timeout=45000, wait_until="domcontentloaded")
                await page.wait_for_timeout(5000)
                html = await page.content()
                n = html.count('class="realTitle"')
            except Exception as e:
                print(f"  LỖI  {url}  ({e})")
                continue
            alive += 1 if n >= 3 else 0
            print(f"  {n:4d} tin  {url}")
            await asyncio.sleep(3)
        await browser.close()

    print(f"\n{alive}/{len(sample)} URL trả về tin đăng.")
    if alive < len(sample):
        print("URL ra 0 tin -> pattern sai hoặc lát đó rỗng thật.")
        print("Nếu toàn bộ URL --cross đều 0 tin, chạy lại không dùng --cross.")


def main():
    wards, types = collect()
    print(f"Tìm thấy trong {DEBUG_HTML}: {len(wards)} phường, {len(types)} loại hình")

    if not wards:
        print("Không thấy URL phường nào. debug_page.html có phải trang")
        print("   danh sách không? Chạy lại Bước 1.")
        return

    urls = [BASE_URL]
    urls += [f"{SITE_ROOT}/nha-dat-ban-tai-{w}-tp-ho-chi-minh/" for w in wards]
    urls += [f"{SITE_ROOT}/nha-dat-ban/{t}-tai-tp-ho-chi-minh/" for t in types]

    if CROSS:
        urls += [
            f"{SITE_ROOT}/nha-dat-ban/{t}-tai-{w}-tp-ho-chi-minh/"
            for t in types for w in wards
        ]

    seen, ordered = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            ordered.append(u)

    head, tail = ordered[0], ordered[1:]
    random.Random(42).shuffle(tail)
    ordered = [head] + tail

    with open(SEEDS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(ordered) + "\n")

    print(f"\nĐã ghi {len(ordered)} URL vào {SEEDS_FILE}"
          f"{' (có --cross)' if CROSS else ''}")
    print("Danh sách đã xáo trộn - dừng giữa chừng vẫn còn mẫu cân đối.")

    print("\n5 URL đầu:")
    for u in ordered[:5]:
        print("  ", u)

    print("\nƯớc lượng: ~26 tin/trang, vài trang mỗi lát.")
    print("Chạy nhiều phiên ngắn thay vì một phiên dài - Bước 6 ghi append")
    print("và đọc lại id cũ, nên chạy lại chỉ lấy tin chưa có.")

    if VERIFY_N:
        sample = ordered[1:1 + VERIFY_N]
        asyncio.run(verify(sample))


if __name__ == "__main__":
    main()