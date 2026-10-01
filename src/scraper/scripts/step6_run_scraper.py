"""
BƯỚC 6: CHẠY SCRAPER VÀ LƯU CSV THÔ

 1. Duyệt toàn bộ seeds.txt (nhiều phường), không chỉ 1 URL.
 2. Kiểm tra độ phủ ngay sau trang đầu tiên - cột bắt buộc rỗng thì dừng
    lập tức, không cào vô ích rồi mới phát hiện CSV hỏng.
 3. Lọc trùng theo listing_id (ổn định hơn URL) - tin VIP xuất hiện lại
    ở nhiều phường và nhiều trang.
 4. Ghi thêm (append) + checkpoint: chạy lại không mất dữ liệu cũ, bị
    chặn giữa chừng vẫn giữ được phần đã cào.

Cách chạy:
    python step6_run_scraper.py
"""
from pathlib import Path
import sys
import asyncio
import csv
import os
import random

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cafeland_config import (
    BASE_URL, PAGE_URL_PATTERN, SEEDS_FILE, RAW_CSV, FIELDNAMES,
    USER_AGENT, MAX_PAGES_PER_SEED, DELAY_RANGE, PAGE_WAIT_MS, MAX_ROWS_PER_SEED,
)
from cafeland_parser import parse_listing_page, coverage_report

MAX_EMPTY_PAGES_PER_SEED = 3


def load_seeds():
    if not os.path.exists(SEEDS_FILE):
        print(f"Chưa có {SEEDS_FILE} - chạy Bước 5 trước. Tạm dùng 1 seed.")
        return [BASE_URL]
    with open(SEEDS_FILE, encoding="utf-8") as f:
        return [ln.strip() for ln in f if ln.strip()]


def load_seen_ids():
    """Đọc lại CSV cũ để chạy tiếp mà không ghi trùng."""
    if not os.path.exists(RAW_CSV):
        return set()
    with open(RAW_CSV, encoding="utf-8-sig", newline="") as f:
        return {r["listing_id"] for r in csv.DictReader(f) if r.get("listing_id")}


async def fetch(page, url):
    await page.goto(url, timeout=45000, wait_until="domcontentloaded")
    await page.wait_for_timeout(PAGE_WAIT_MS)
    return await page.content()


async def main():
    seeds = load_seeds()
    seen = load_seen_ids()
    if seen:
        print(f"Đã có {len(seen)} tin trong {RAW_CSV}, sẽ chạy tiếp.")

    is_new_file = not os.path.exists(RAW_CSV)
    total_new = 0
    checked_quality = False

    with open(RAW_CSV, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if is_new_file:
            writer.writeheader()

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page(
                user_agent=USER_AGENT, locale="vi-VN",
                viewport={"width": 1366, "height": 900},
            )

            for si, seed in enumerate(seeds, 1):
                seed_new = 0
                empty_streak = 0
                for page_num in range(1, MAX_PAGES_PER_SEED + 1):
                    url = seed if page_num == 1 else PAGE_URL_PATTERN.format(
                        base_url=seed, page_num=page_num)

                    try:
                        html = await fetch(page, url)
                    except Exception as e:
                        print(f"  lỗi tải {url}: {e}")
                        break

                    items = parse_listing_page(html, url)
                    if not items:
                        break

                    # Chốt chặn chất lượng, chỉ kiểm 1 lần ở trang đầu tiên
                    if not checked_quality:
                        _, ok = coverage_report(items)
                        checked_quality = True
                        if not ok:
                            print("\nDừng: cột bắt buộc thiếu dữ liệu.")
                            print("Sửa selector trong cafeland_config.py, chạy")
                            print("lại Bước 4 cho xanh, rồi chạy lại Bước 6.")
                            await browser.close()
                            return
                        print()

                    new = [it for it in items if it["listing_id"] not in seen]

                    # Phải 3 trang liên tiếp không có tin mới mới bỏ seed.
                    # Một trang trùng hoàn toàn có thể chỉ là trang toàn tin
                    # VIP đã gặp ở lát khác - bỏ ngay là cắt oan, mất phần đuôi.
                    if not new:
                        empty_streak += 1
                        if empty_streak >= MAX_EMPTY_PAGES_PER_SEED:
                            break
                        await asyncio.sleep(random.uniform(*DELAY_RANGE))
                        continue
                    empty_streak = 0

                    # Cắt chính xác ở trần của seed: trang cuối thường dư
                    # vài tin, không cắt thì seed lấy 78 chứ không phải 60.
                    room = MAX_ROWS_PER_SEED - seed_new
                    if len(new) > room:
                        new = new[:room]

                    for it in new:
                        seen.add(it["listing_id"])
                        writer.writerow(it)
                    f.flush()
                    seed_new += len(new)
                    total_new += len(new)

                    # Đủ trần của seed này -> sang seed kế tiếp, kể cả khi
                    # lát còn tin. Chống lệch: không để vài phường đông tin
                    # chiếm phần lớn bộ dữ liệu.
                    if seed_new >= MAX_ROWS_PER_SEED:
                        break

                    await asyncio.sleep(random.uniform(*DELAY_RANGE))

                print(f"[{si}/{len(seeds)}] +{seed_new:2d} tin "
                      f"(tổng {len(seen)}) | {seed.split('/')[-2]}")

            await browser.close()

    print(f"\nXong. Thêm {total_new} tin mới, tổng {len(seen)} tin trong {RAW_CSV}.")
    print("Muốn thêm dữ liệu: chạy lại script này vào phiên sau (đọc lại id")
    print("cũ nên chỉ lấy tin mới), hoặc sinh seed bằng --cross ở Bước 5.")


if __name__ == "__main__":
    asyncio.run(main())