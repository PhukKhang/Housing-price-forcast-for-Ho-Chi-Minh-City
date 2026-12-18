# Cleaning notes - CafeLand

## Phạm vi dữ liệu

- Dữ liệu nguồn chuẩn hóa: `data/processed/cafeland_standardized.csv` (tạo từ `data/raw/cafeland_raw.csv`, 10.532 dòng × 30 cột; file raw không bị chỉnh sửa).
- Sau khi bỏ 139 bản ghi trùng theo `listing_id`, nhánh EDA (`cafeland_cleaned.csv`) còn **10.393 dòng × 35 cột**.
- Nhánh lọc nghiêm ngặt (`cafeland_cleaned_filtered.csv`) còn **9.252 dòng × 35 cột**.
- `poster_name` được loại khỏi dữ liệu đầu ra vì chứa thông tin nhận dạng người đăng và không cần cho phân tích giá.

## Quyết định theo biến

| Biến | Tình trạng trước xử lý | Cách xử lý | Lý do |
|---|---|---|---|
| `price_text` -> `price_billion` | 275 giá không chuyển được, chủ yếu là `Thương lượng` | Đổi `tỷ` và `triệu` về tỷ đồng (nhân `area_m2` nếu rao theo `/m2`); nhánh EDA điền median theo `property_type` chi tiết, nhánh nghiêm ngặt loại bỏ | Giữ mẫu cho biểu đồ EDA và tránh tạo giá giả ở nhánh phân tích giá |
| `area_text` -> `area_m2` | 975 diện tích không chuyển được | Trích số diện tích; nhánh EDA điền median theo `property_type`, nhánh nghiêm ngặt loại bỏ | Tránh làm méo phân tích giá/m2 ở nhánh nghiêm ngặt |
| `posted_at` | Định dạng ngày Việt Nam `DD-MM-YYYY HH:MM:SS` | Chuẩn hóa sang `datetime64[ns]`, lỗi chuyển thành `NaT` | Bảo toàn mốc thời gian chính xác |
| `location`, `ward`, `province` | 2 dòng thiếu `ward` | Tách thành `ward` và `province`; giá trị thiếu điền `Không rõ` | Khu vực là biến quan trọng nên không loại bản ghi chỉ vì thiếu nhãn |
| `property_type` | Thiếu ~8,22% (866 dòng trong `standardized`) | Trích xuất 8 loại hình chi tiết từ `title` & `description`, nhóm chưa xác định gán `khác` | Phản ánh sát phân khúc hơn cách gom 4 nhóm thô |
| `bedrooms`, `toilets`, `floors`, `frontage_m`, `legal_status` | Missing cao (70%–89%) | Tạo cờ báo có dữ liệu (`has_bedrooms`, `has_floors`, `has_frontage`, `has_legal`), giữ `NaN` để Pipeline ở `step05` xử lý trên `X_train` | Giữ tín hiệu cấu trúc mà không gây data leakage |
| `is_uytin`, `is_vip`, `is_negotiable` & 6 cờ ngữ cảnh | Trường trạng thái & từ khóa hẻm/góc/nội thất/dòng tiền/đất NN | Chuẩn hóa về Boolean hoặc nhị phân `0/1` | Bổ sung thông tin vị trí vi mô và công năng cho mô hình |
| `price_billion` | 1.342 giá trị bị đánh dấu IQR ở nhánh EDA | Nhánh EDA winsorize theo Q1 - 1.5*IQR và Q3 + 1.5*IQR | Giữ quan sát cho trực quan hóa nhưng giảm ảnh hưởng tin cực đoan |
| `area_m2` | 1.600 diện tích bị đánh dấu IQR ở nhánh EDA | Nhánh EDA winsorize theo cùng ngưỡng IQR | Tránh một vài diện tích cực lớn chi phối biểu đồ |

## Kiểm tra sau xử lý

- Không ghi đè dữ liệu raw.
- `cafeland_cleaned.csv` (10.393 dòng × 35 cột) là đầu vào của `build_features` và các biểu đồ EDA trong `step04`.
- `cafeland_features.csv` (10.393 dòng × 49 cột) bổ sung `price_per_m2`, `price_segment`, `location_code` và các cột one-hot cho `property_type` (9 nhóm) và `area_group` (4 nhóm), đồng thời giữ lại `text_full`, các biến kết cấu, `ward`, `province`, `legal_status` và các cờ ngữ cảnh.
- Cần lưu ý rằng winsorize IQR trên `cafeland_cleaned.csv` kẹp các tài sản giá cao về ngưỡng trần (~29,5 tỷ); có thể đánh giá thêm trên nhánh `cafeland_cleaned_filtered.csv` nếu mục tiêu là dự đoán không giới hạn trần ở phân khúc cao cấp.

## Phân tích bản chất missing

Tỷ lệ missing quan sát theo 9 loại hình (`property_type` sau chuẩn hóa ở `step02`) cho thấy giá và diện tích không thiếu đồng đều:

| Loại hình (`property_type`) | Thiếu giá (%) | Thiếu diện tích (%) |
|---|---:|---:|
| `shophouse` | 20.00% | 11.67% |
| `khác` | 9.82% | 22.17% |
| `khách sạn` | 7.69% | 11.54% |
| `căn hộ` | 6.55% | 37.21% |
| `biệt thự` | 3.05% | 11.17% |
| `nhà mặt tiền` | 1.16% | 2.44% |
| `đất` | 0.53% | 0.33% |
| `nhà phố` | 0.41% | 0.64% |
| `kho xưởng` | 0.00% | 0.00% |

Vì tỷ lệ khác nhau rõ rệt theo nhóm, dữ liệu không nên mặc định là MCAR. Với `Thương lượng`, MNAR là giả thuyết hợp lý vì việc không công khai giá có thể phụ thuộc vào hành vi người đăng; tuy nhiên dữ liệu quan sát hiện có chưa đủ để khẳng định cơ chế. Vì vậy nhóm dùng median theo nhóm cho EDA, đồng thời duy trì nhánh nghiêm ngặt để kiểm tra độ nhạy.

## Độ nhạy theo chiến lược

- Nhánh EDA median theo nhóm (chưa winsorize, bỏ trùng `listing_id`): giữ **10.393 dòng**, median giá/m² khoảng **51,41 triệu/m²** (sau winsorize trên `cafeland_cleaned.csv` là **55,40 triệu/m²**).
- Nhánh giá nghiêm ngặt (`cafeland_cleaned_filtered.csv`): giữ **9.252 dòng** sau khi loại missing giá/diện tích, trùng, tin rác và outlier giá/m², median giá/m² khoảng **49,29 triệu/m²**. Chênh lệch này được báo cáo để tránh trình bày một kết luận duy nhất như thể không phụ thuộc phương pháp làm sạch.
