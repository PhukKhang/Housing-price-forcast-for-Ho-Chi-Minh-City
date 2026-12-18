# DATA DICTIONARY (TỪ ĐIỂN DỮ LIỆU) - BẤT ĐỘNG SẢN TP.HCM (CAFELAND)

**Học phần:** Lập trình Phân tích Dữ liệu (Data Analysis Programming) - 2101681  
**Dự án:** Dự đoán giá nhà ở tại TP.HCM dựa trên dữ liệu CafeLand  
**Bộ dữ liệu:** `cafeland_standardized.csv` / `cafeland_standardized.parquet`  
**Quy mô:** 10.532 dòng x 30 thuộc tính (Biến)  
**Ngày cập nhật:** Tháng 12/2026  

---

## 1. Cấu trúc Từ điển Dữ liệu (Data Dictionary Table)

| STT | Tên biến (Field Name) | Kiểu dữ liệu (Data Type) | Đơn vị đo (Unit) | Ý nghĩa nghiệp vụ (Description) | Nguồn gốc (Source) | Tỷ lệ Missing (%) | Ví dụ mẫu (Sample Value) |
|:---:|:---|:---:|:---:|:---|:---:|:---:|:---|
| 1 | `listing_id` | `int64` | ID | Mã định danh duy nhất của tin rao bất động sản trên CafeLand | Nguồn CafeLand | 0.00% | `3189838` |
| 2 | `title` | `string` / `object` | Text | Tiêu đề tin đăng rao bán BĐS do môi giới / chủ nhà nhập | Nguồn CafeLand | 0.00% | `BÁN NHÀ MẶT TIỀN TÂN XUÂN, HÓC MÔN...` |
| 3 | `price_text` | `string` / `object` | Text | Chuỗi giá niêm yết gốc trước khi quy đổi | Nguồn CafeLand | 0.00% | `5.35 tỷ`, `Thương lượng` |
| 4 | `area_text` | `string` / `object` | Text | Chuỗi diện tích gốc trước khi quy đổi | Nguồn CafeLand | 0.00% | `72m2`, `100m²` |
| 5 | `description` | `string` / `object` | Text | Mô tả chi tiết nội dung tin đăng (đã chuẩn hóa thiếu thành chuỗi rỗng) | Nguồn CafeLand | 0.00% | `Nhà 1 trệt 2 lầu hẻm xe hơi...` |
| 6 | `text_full` | `string` / `object` | Text | Chuỗi ghép `title + description` phục vụ trích xuất đặc trưng văn bản (TF-IDF + SVD) | Ghép từ `title`, `description` | 0.00% | `BÁN NHÀ MẶT TIỀN... Nhà 1 trệt...` |
| 7 | `location` | `string` / `object` | Text | Chuỗi địa chỉ hiển thị gốc (gồm Phường/Xã và Tỉnh/Thành phố) | Nguồn CafeLand | 0.00% | `Vũng Tàu, TP. Hồ Chí Minh` |
| 8 | `ward` | `string` / `object` | Danh mục | Đơn vị hành chính cấp cơ sở (Phường, Xã hoặc Thị trấn/Quận trực thuộc) | Bóc tách từ `location` | 0.02% (2 dòng) | `Phú Mỹ`, `An Lạc`, `Bình Tân` |
| 9 | `province` | `string` / `object` | Danh mục | Đơn vị hành chính cấp tỉnh / thành phố trung tâm | Bóc tách từ `location` | 0.00% | `TP. Hồ Chí Minh` |
| 10 | `property_type` | `string` / `object` | Danh mục | Phân loại loại hình BĐS: *căn hộ, nhà phố, nhà mặt tiền, biệt thự, shophouse, đất, kho xưởng, khách sạn* | Bóc tách từ `title` & `description` | 8.22% | `nhà phố`, `căn hộ`, `nhà mặt tiền` |
| 11 | `price_billion` | `float64` | Tỷ VNĐ | **Biến mục tiêu (Target)**: Tổng giá trị rao bán của bất động sản quy về đơn vị tỷ VNĐ | Chuẩn hóa từ `price_text` | 2.61% | `5.35`, `18.0`, `2.99` |
| 12 | `area_m2` | `float64` | $m^2$ | Diện tích sử dụng hoặc diện tích khuôn viên đất | Chuẩn hóa từ `area_text` | 9.26% | `72.0`, `100.0`, `454.0` |
| 13 | `price_per_m2_million` | `float64` | Triệu VNĐ/$m^2$ | Đơn giá trên mỗi mét vuông (tính bằng: `(price_billion * 1000) / area_m2`) | Tính toán (NumPy vectorization) | 10.14% | `53.5`, `39.7`, `41.5` |
| 14 | `bedrooms` | `float64` / `int` | Phòng | Số lượng phòng ngủ của bất động sản | Bóc tách từ `title` & `description` | 76.03% | `2.0`, `3.0`, `4.0` |
| 15 | `toilets` | `float64` / `int` | Phòng | Số lượng phòng tắm / phòng vệ sinh (WC) | Bóc tách từ `title` & `description` | 88.20% | `2.0`, `3.0` |
| 16 | `floors` | `float64` / `int` | Tầng | Số tầng lầu / chiều cao công trình nhà ở | Bóc tách từ `title` & `description` | 70.03% | `1.0`, `2.0`, `3.0` |
| 17 | `frontage_m` | `float64` | Mét (m) | Chiều rộng mặt tiền tiếp giáp đường/ngõ | Bóc tách từ `title` & `description` | 88.72% | `5.0`, `6.5`, `10.0` |
| 18 | `legal_status` | `string` / `object` | Danh mục | Tình trạng pháp lý giấy tờ: *sổ hồng riêng, sổ hồng, sổ đỏ, hợp đồng mua bán, giấy tờ tay* | Bóc tách từ `title` & `description` | 85.79% | `sổ hồng riêng`, `sổ đỏ` |
| 19 | `is_negotiable` | `bool` | Boolean | Cờ đánh dấu giá "Thỏa thuận / Thương lượng / Liên hệ" (không có giá niêm yết cố định) | Chuẩn hóa từ `price_text` | 0.00% | `False`, `True` |
| 20 | `is_uytin` | `bool` | Boolean | Huy hiệu nhà môi giới uy tín được chứng thực bởi nền tảng CafeLand | Nguồn CafeLand | 0.00% | `True`, `False` |
| 21 | `is_vip` | `bool` | Boolean | Cờ đánh dấu tin đăng trả phí loại VIP (độ ưu tiên hiển thị cao) | Nguồn CafeLand | 0.00% | `True`, `False` |
| 22 | `is_car_alley` | `int64` | Nhị phân (`0/1`) | Cờ phát hiện hẻm xe hơi / hẻm ô tô từ tiêu đề và mô tả | Bóc tách từ `title` & `description` | 0.00% | `0`, `1` |
| 23 | `is_alley` | `int64` | Nhị phân (`0/1`) | Cờ phát hiện bất động sản nằm trong hẻm / ngõ | Bóc tách từ `title` & `description` | 0.00% | `0`, `1` |
| 24 | `is_corner` | `int64` | Nhị phân (`0/1`) | Cờ phát hiện căn góc / lô góc / 2 mặt tiền | Bóc tách từ `title` & `description` | 0.00% | `0`, `1` |
| 25 | `has_furniture` | `int64` | Nhị phân (`0/1`) | Cờ phát hiện tin có nêu đầy đủ nội thất / nội thất cao cấp | Bóc tách từ `title` & `description` | 0.00% | `0`, `1` |
| 26 | `is_cashflow` | `int64` | Nhị phân (`0/1`) | Cờ phát hiện bất động sản dòng tiền / cho thuê / CHDV / phòng trọ | Bóc tách từ `title` & `description` | 0.00% | `0`, `1` |
| 27 | `is_agricultural_land` | `int64` | Nhị phân (`0/1`) | Cờ phát hiện đất nông nghiệp / đất vườn / đất cây lâu năm | Bóc tách từ `title` & `description` | 0.00% | `0`, `1` |
| 28 | `posted_at` | `datetime64[ns]` | Ngày Giờ | Mốc thời gian tin được đăng hoặc làm mới trên sàn (`YYYY-MM-DD HH:MM:SS`) | Chuẩn hóa từ `posted_at` gốc | 0.00% | `2026-04-29 14:47:00` |
| 29 | `listing_url` | `string` / `object` | URL | Liên kết chi tiết trực tiếp đến bài đăng trên `nhadat.cafeland.vn` | Nguồn CafeLand | 0.00% | `https://nhadat.cafeland.vn/...` |
| 30 | `source_page` | `string` / `object` | URL | Liên kết trang danh mục theo khu vực cào dữ liệu | Nguồn CafeLand | 0.00% | `https://nhadat.cafeland.vn/...` |

---

## 2. Ghi nhận Đánh giá Chất lượng Dữ liệu ban đầu (Initial Data Quality Assessment)

1. **Khuyết thiếu (Missing Data):**
   * Biến mục tiêu `price_billion` chỉ thiếu **2.61%** (chủ yếu là các tin rao "Giá thỏa thuận" hoặc "Thương lượng"). Theo nguyên tắc mô hình hóa bài toán hồi quy (Regression), `step02` gán `np.nan` thay vì điền giá trị 0 hoặc mean/median để tránh làm lệch phân phối thực tế. Ở nhánh làm sạch nghiêm ngặt (`step03`), các dòng thiếu target sẽ bị loại bỏ.
   * Biến `area_m2` thiếu **9.26%**, được kiểm tra riêng giữa nhánh giữ mẫu EDA (`cafeland_cleaned.csv`) và nhánh nghiêm ngặt (`cafeland_cleaned_filtered.csv`).
   * Các trường bóc tách từ văn bản tự do (`bedrooms`, `toilets`, `floors`, `frontage_m`, `legal_status`) có tỷ lệ missing cao (70% - 88%) do chủ nhà/môi giới không viết chi tiết trong tiêu đề và mô tả. Khi đưa vào mô hình, pipeline tạo thêm các cờ báo thiếu (`has_bedrooms`, `has_floors`, `has_frontage`, `has_legal`) và chỉ thực hiện imputation trên tập Train.
2. **Trùng lặp (Duplicates):**
   * Trong `cafeland_raw.csv` và `cafeland_standardized.csv` (10.532 dòng) có **139 dòng** trùng `listing_id`, được loại bỏ ở bước làm sạch (`step03` và `src/cleaning.py`) để còn **10.393 dòng** duy nhất.
3. **Bất nhất quán (Data Inconsistencies):**
   * Chuỗi giá thô lẫn lộn các đơn vị "tỷ", "triệu" và đơn vị giá theo mét vuông ("triệu/m2"). Pipeline đã nhân với `area_m2` để quy về tổng giá trị tài sản đồng nhất.
   * Đã sửa triệt để lỗi parse thời gian `posted_at`, đảm bảo 100% bản ghi được chuyển đổi thành đối tượng `datetime64` hợp lệ.
   * Cột nhạy cảm `poster_name` chứa họ tên thật của người đăng tin đã được chủ động loại bỏ khỏi tập dữ liệu phân tích nhằm tuân thủ chính sách bảo vệ dữ liệu cá nhân và liêm chính học thuật.
