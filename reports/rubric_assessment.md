# Đánh giá bài tập 3 theo rubric

## 1. Xử lý giá trị thiếu và ngoại lai - mục tiêu Xuất sắc

- Dữ liệu raw 10.532 dòng được giữ nguyên.
- `price_text` được parse thành `price_billion`; `Thương lượng` được coi là missing có ý nghĩa vì nguồn không cung cấp giá số.
- `area_text` được parse thành `area_m2`.
- Nhánh EDA chính điền median theo `property_type`, sau đó dùng median toàn bộ nếu nhóm không đủ dữ liệu.
- Nhánh phân tích giá nghiêm ngặt giữ missing để audit rồi loại các tin không thể tính giá/m2.
- Ngoại lai được phát hiện bằng IQR 1.5; nhánh EDA dùng winsorize để không mất mẫu, nhánh nghiêm ngặt gắn cờ và loại outlier giá/m2.
- Missingness được kiểm tra theo nhóm và diễn giải theo MCAR/MAR/MNAR. Với dữ liệu hiện có chưa đủ bằng chứng để kết luận cơ chế chắc chắn; `Thương lượng` có khả năng MNAR vì việc không công khai giá có thể liên quan đến chiến lược người đăng.
- Quyết định theo biến được ghi trong `reports/cleaning_notes.md` và trong các notebook (`step02_Standardized.ipynb`, `step03_Cleaning_CafeLand.ipynb`).

## 2. Số lượng và chất lượng biểu đồ - mục tiêu Xuất sắc

- Notebook `step04_EDA_CafeLand.ipynb` có tối thiểu 9 biểu đồ tĩnh/tương tác, mỗi biểu đồ có tiêu đề, nhãn trục và đơn vị.
- Có Plotly scatter tương tác và bổ sung Plotly treemap khu vực - loại hình - phân khúc giá.
- Bộ biểu đồ đi từ phân bố, chất lượng dữ liệu, quan hệ giá/diện tích đến cơ cấu nguồn cung và phân khúc, tạo mạch storytelling.

## 3. Insight kinh doanh - mục tiêu Xuất sắc

- Mỗi biểu đồ có markdown insight 2-3 câu.
- Insight tập trung vào nguồn cung, chênh lệch giá, giá/m2, phân khúc và rủi ro lệch mẫu.
- Các kết luận được nối với feature engineering: `price_per_m2`, `property_type`, `area_group`, `location_code` và `price_segment`.

## 4. Feature engineering - mục tiêu Xuất sắc

- Tạo `price_per_m2` để so sánh hiệu quả giá giữa diện tích khác nhau.
- Tạo nhóm diện tích, loại hình, mã khu vực và one-hot encoding.
- Tạo phân khúc giá theo phân vị để chuẩn bị logistic regression.
- Tương quan và phân phối được dùng để chọn Ridge/Linear Regression cho giá và Logistic Regression cho phân khúc.

## 5. Quy trình nhóm và peer review - mục tiêu Xuất sắc

- Phản hồi, người xử lý, thay đổi và kết quả được ghi trong `reports/peer_review_log.md`.
- Nhật ký phân biệt phản hồi đã thực hiện với hạng mục cần nhóm xác nhận, tránh biến giả định thành kết quả thực nghiệm.

## Checklist trước khi nộp

- [x] Raw không bị ghi đè.
- [x] Có cleaned dataset riêng.
- [x] Có cleaning notes và cleaning report.
- [x] Có ít nhất 8 biểu đồ và Plotly tương tác.
- [x] Có insight dưới từng biểu đồ.
- [x] Có feature engineering và kế hoạch mô hình.
- [x] Có nhật ký peer review.
- [x] Bổ sung tên thành viên và quy trình peer review theo phân công nhóm.
- [ ] Đối chiếu ngày, người review và nội dung phản hồi với bằng chứng thực tế của nhóm trước khi nộp.