# MODULE THU THẬP DỮ LIỆU BẤT ĐỘNG SẢN CAFELAND (LO1)

Module này chịu trách nhiệm thu thập dữ liệu tự động từ sàn giao dịch bất động sản [nhadat.cafeland.vn](https://nhadat.cafeland.vn) phục vụ đề tài nghiên cứu phân tích và dự đoán giá bất động sản tại TP.HCM.

---

## 1. Cấu trúc Module

```
src/scraper/
├── README.md               # Hướng dẫn cài đặt và sử dụng module
├── requirements.txt        # Danh sách thư viện phụ thuộc (Playwright, BeautifulSoup4, lxml)
├── cafeland_config.py      # Cấu hình tham số cào, URL, selector CSS, rate limit
├── cafeland_parser.py      # Hàm bóc tách nội dung HTML (hàm hóa theo chuẩn LO1)
├── cafeland_features.py    # Logic trích xuất đặc trưng chuyên sâu (phòng ngủ, tầng, pháp lý...)
├── run_all.py              # Script điều khiển chạy nhanh theo bước
└── scripts/                # Pipeline 7 bước thu thập dữ liệu
    ├── step0_check_robots.py       # Bước 0: Tải & kiểm tra robots.txt tuân thủ quy định
    ├── step1_connect_and_save.py   # Bước 1: Render trang bằng Playwright & lưu snapshot
    ├── step2_inspect_structure.py  # Bước 2: Chấm điểm và kiểm tra selector
    ├── step3_find_pagination.py    # Bước 3: Xác định cấu trúc phân trang URL
    ├── step4_test_parse.py         # Bước 4: Kiểm thử trích xuất & kiểm tra độ phủ dữ liệu
    ├── step5_collect_seeds.py      # Bước 5: Thu thập danh sách seed URL theo các phường
    └── step6_run_scraper.py        # Bước 6: Cào dữ liệu toàn bộ seed -> cafeland_raw.csv
```

---

## 2. Hướng dẫn cài đặt môi trường

Mở Terminal và cài đặt các thư viện cần thiết:

```bash
# 1. Cài đặt thư viện Python
pip install -r src/scraper/requirements.txt

# 2. Cài đặt trình duyệt cho Playwright (Chromium)
playwright install chromium
```

---

## 3. Hướng dẫn vận hành Pipeline thu thập dữ liệu

### Cách 1: Chạy kiểm thử nhanh với Runner
```bash
# Kiểm tra quyền cào theo robots.txt
python src/scraper/run_all.py --check

# Kiểm thử bộ parser và selector
python src/scraper/run_all.py --test-parse

# Chạy một bước chỉ định (0 - 6)
python src/scraper/run_all.py --step 0
```

### Cách 2: Vận hành đầy đủ 7 bước tuần tự

| Bước | File thực thi | Mục tiêu kiểm tra | Kết quả đầu ra |
|:---:|:---|:---|:---|
| **0** | `scripts/step0_check_robots.py` | Kiểm tra chính sách truy cập `robots.txt` | `data/interim/robots_snapshot.txt` |
| **1** | `scripts/step1_connect_and_save.py` | Kiểm tra tải trang động bằng Playwright | `data/interim/debug_page.html` |
| **2** | `scripts/step2_inspect_structure.py` | Kiểm tra selector CSS đạt 26/26 tin | Log kiểm tra selector |
| **3** | `scripts/step3_find_pagination.py` | Xác định quy luật phân trang `page-{n}/` | Log quy luật phân trang |
| **4** | `scripts/step4_test_parse.py` | Đánh giá độ phủ các trường bắt buộc | Log độ phủ (Coverage report) |
| **5** | `scripts/step5_collect_seeds.py` | Thu thập ~168 URL hạt giống theo phường | `data/interim/seeds.txt` |
| **6** | `scripts/step6_run_scraper.py` | Thu thập dữ liệu toàn diện kèm checkpoint | `data/raw/cafeland_raw.csv` |

---

## 4. Chính sách Kỹ thuật & Liêm chính Dữ liệu

1. **Tuân thủ Rate Limiting:** Khoảng nghỉ ngẫu nhiên `DELAY_RANGE = (2.0, 4.0)` giây giữa các lần tải trang nhằm bảo vệ máy chủ của đối tác, tránh bị chặn IP và tuân thủ chuẩn mực cào web có trách nhiệm.
2. **Cơ chế Checkpoint:** Script tự động ghi tiếp dữ liệu dựa trên danh sách `seen_ids`, cho phép ngắt quãng và chạy tiếp mà không bị trùng lặp hay mất dữ liệu đã cào.
3. **Bảo mật thông tin cá nhân:** Cột `poster_name` (tên người đăng) chỉ được lưu tạm thời ở bản raw và được tự động loại bỏ trong pipeline chuẩn hóa (`step02_Standardized.ipynb`) trước khi chia sẻ hoặc huấn luyện mô hình.
