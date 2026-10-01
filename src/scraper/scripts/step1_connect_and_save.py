"""
BƯỚC 1: MỞ TRANG DANH SÁCH VÀ LƯU HTML

Cách chạy:
    python step1_connect_and_save.py
"""
from pathlib import Path
import asyncio
import sys

from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cafeland_config import BASE_URL, DEBUG_HTML, USER_AGENT, PAGE_WAIT_MS

BLOCK_SIGNALS = ["security verification", "access denied", "just a moment",
                 "checking your browser", "verify you are human"]


def visible_text(html):
    """Text người dùng thật sự nhìn thấy - đã bỏ script/style/template."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "template"]):
        tag.decompose()
    return soup.get_text(" ", strip=True).lower()


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=100)
        page = await browser.new_page(
            user_agent=USER_AGENT, locale="vi-VN",
            viewport={"width": 1366, "height": 900},
        )

        print("Đang mở:", BASE_URL)
        await page.goto(BASE_URL, timeout=45000, wait_until="domcontentloaded")
        await page.wait_for_timeout(PAGE_WAIT_MS)

        # Cuộn xuống để khối phân trang và menu lọc khu vực được render
        for _ in range(3):
            await page.mouse.wheel(0, 2500)
            await page.wait_for_timeout(1200)
        await page.wait_for_timeout(2000)

        html = await page.content()
        with open(DEBUG_HTML, "w", encoding="utf-8") as f:
            f.write(html)

        n_cards = html.count('class="realTitle"')
        n_ward_links = html.count("/nha-dat-ban-tai-")
        hits = [s for s in BLOCK_SIGNALS if s in visible_text(html)]

        print(f"\nĐã lưu {DEBUG_HTML}")
        print("Độ dài HTML:", f"{len(html):,}")
        print("Số tin đăng:", n_cards)
        print("Link khu vực (Bước 5 cần):", n_ward_links)
        print("Chuỗi chặn trong TEXT nhìn thấy:", hits or "không có")

        if n_cards >= 5:
            print(f"\nOK - bóc được {n_cards} tin. Không bị chặn.")
            if n_ward_links < 50:
                print("Nhưng ít link khu vực. Bước 5 sẽ sinh được ít seed.")
                print("Thử tăng số nhịp cuộn ở trên rồi chạy lại.")
            else:
                print("Menu lọc khu vực đầy đủ. Sang Bước 2.")
        elif hits and len(html) < 200_000:
            print("\nBỊ CHẶN THẬT. Nghỉ vài giờ rồi thử lại.")
        else:
            print("\nKhông có tin nhưng không giống trang chặn.")
            print("JS chưa render xong - tăng PAGE_WAIT_MS trong config.")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())