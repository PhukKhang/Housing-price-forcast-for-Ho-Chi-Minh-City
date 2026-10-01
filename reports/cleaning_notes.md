# Cleaning notes - CafeLand

## Phạm vi dữ liệu

- Dữ liệu đầu vào: `data/raw/cafeland_raw.csv`.
- Raw có 10.532 dòng và 12 cột; file raw không bị chỉnh sửa.
- Sau khi bỏ bản ghi trùng theo `listing_id`, bộ cleaned còn 10.393 dòng.
- `poster_name` được loại khỏi dữ liệu đầu ra vì chứa thông tin nhận dạng người đăng và không cần cho phân tích giá.

## Quyết định theo biến

| Biến | Tình trạng trước xử lý | Cách xử lý | Lý do |
|---|---:|---|---|
| `price_text` -> `price_billion` | 275 giá không chuyển được, chủ yếu là `Thương lượng` | Đổi `tỷ` và `triệu` về tỷ đồng; điền median theo `property_type`, sau đó dùng median toàn bộ nếu nhóm không có median | Median ít bị kéo lệch bởi các tin rất đắt |
| `area_text` -> `area_m2` | 975 diện tích không chuyển được | Trích số đầu tiên từ text; điền median theo `property_type`, sau đó median toàn bộ | Giữ lại tin đăng thay vì xóa hàng loạt |
| `posted_at` | Có thể thiếu hoặc sai định dạng | Parse `dayfirst=True`, lỗi chuyển thành `NaT` | Không bịa ngày khi nguồn không cung cấp giá trị hợp lệ |
| `location` | Có thể thiếu | Điền `Không rõ`, giữ nguyên địa danh trong raw | Khu vực là biến quan trọng nên không loại bản ghi chỉ vì thiếu nhãn |
| `is_uytin`, `is_vip` | Trường trạng thái dạng text/boolean | Chuẩn hóa về Boolean, thiếu thành `False` | Phù hợp với phân tích và mô hình hóa |
| `price_billion` | 1.394 giá trị bị đánh dấu IQR | Winsorize theo ngưỡng Q1 - 1.5*IQR và Q3 + 1.5*IQR | Giữ quan sát nhưng giảm ảnh hưởng của tin cực đoan |
| `area_m2` | 1.570 diện tích bị đánh dấu IQR | Winsorize theo cùng ngưỡng IQR | Tránh một vài diện tích cực lớn chi phối biểu đồ và tương quan |

## Kiểm tra sau xử lý

- Không ghi đè dữ liệu raw.
- Các cột số dùng cho EDA là `price_billion` và `area_m2`.
- `cafeland_cleaned.csv` là đầu vào của feature engineering và biểu đồ.
- `cafeland_features.csv` bổ sung `price_per_m2`, `price_segment`, `location_code` và các cột one-hot.
- Cần xem lại các ngưỡng IQR nếu Bài tập 4 chọn mục tiêu dự đoán giá ở phân khúc cao cấp, vì winsorize có thể làm giảm tín hiệu của phân khúc này.

## Phân tích bản chất missing

Tỷ lệ missing quan sát theo loại hình cho thấy giá và diện tích không thiếu đồng đều:

| Loại hình suy ra từ tiêu đề | Thiếu giá | Thiếu diện tích |
|---|---:|---:|
| Căn hộ | 3,77% | 27,87% |
| Khác | 11,45% | 37,22% |
| Nhà | 0,98% | 2,88% |
| Đất | 0,93% | 0,68% |

Vì tỷ lệ khác nhau theo nhóm, dữ liệu không nên mặc định là MCAR. Với `Thương lượng`, MNAR là giả thuyết hợp lý vì việc không công khai giá có thể phụ thuộc vào hành vi người đăng; tuy nhiên dữ liệu quan sát hiện có chưa đủ để khẳng định cơ chế. Vì vậy nhóm dùng median theo nhóm cho EDA, đồng thời duy trì nhánh nghiêm ngặt để kiểm tra độ nhạy.

## Độ nhạy theo chiến lược

- Nhánh EDA median theo nhóm: giữ 10.393 dòng sau khi loại 139 bản ghi trùng để mô tả cơ cấu và biểu đồ.
- Nhánh giá nghiêm ngặt: giữ 9.252 dòng sau khi loại missing giá/diện tích, trùng, tin rác và outlier giá/m2.
- Median giá/m2 tương ứng khoảng 50,00 triệu/m2 và 49,29 triệu/m2. Chênh lệch này được báo cáo để tránh trình bày một kết luận duy nhất như thể không phụ thuộc phương pháp làm sạch.