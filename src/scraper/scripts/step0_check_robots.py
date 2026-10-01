"""
BƯỚC 0: KHẢO SÁT robots.txt

Cách chạy:
    python step0_check_robots.py
"""

from pathlib import Path
import sys
import urllib.request
import urllib.robotparser

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cafeland_config import SITE_ROOT, BASE_URL, USER_AGENT, ROBOTS_SNAPSHOT

ROBOTS_URL = SITE_ROOT + "/robots.txt"

URLS_TO_CHECK = [
    BASE_URL,
    BASE_URL + "page-2/",
    SITE_ROOT + "/nha-dat-ban-tai-binh-thanh-tp-ho-chi-minh/",
    SITE_ROOT + "/nha-dat-ban/ban-can-ho-chung-cu-tai-tp-ho-chi-minh/",
]


def main():
    req = urllib.request.Request(ROBOTS_URL, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"Không tải được {ROBOTS_URL}: {e}")
        print("Site không có robots.txt cũng là một kết quả - ghi nhận vào báo cáo.")
        return

    print("Nội dung robots.txt:")
    print(raw.strip() or "(rỗng)")

    rp = urllib.robotparser.RobotFileParser()
    rp.parse(raw.splitlines())

    print("\n== Quyền crawl từng URL sẽ dùng ==")
    for url in URLS_TO_CHECK:
        print(f"  {'CHO PHÉP' if rp.can_fetch(USER_AGENT, url) else 'BỊ CẤM  '}  {url}")

    delay = rp.crawl_delay(USER_AGENT)
    print("\nCrawl-delay khai báo:", delay if delay else "không có (tự đặt 2-4s)")
    if delay:
        print("Nếu số này lớn hơn DELAY_RANGE trong cafeland_config.py,")
        print("   hãy tăng DELAY_RANGE cho khớp.")

    with open(ROBOTS_SNAPSHOT, "w", encoding="utf-8") as f:
        f.write(raw)
    print(f"Đã lưu {ROBOTS_SNAPSHOT}.")


if __name__ == "__main__":
    main()