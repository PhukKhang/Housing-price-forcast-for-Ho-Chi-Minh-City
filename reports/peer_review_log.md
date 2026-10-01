# Quy trình làm việc nhóm và peer review

## Thành viên và phân công

| MSSV | Họ và tên | Vai trò | Phần việc chính |
|---|---|---|---|
| 24675011 | Trần Thị Yến Nhi | Data Engineer | Khảo sát `robots.txt`, xây dựng tool cào dữ liệu bất động sản và CafeLand bằng Playwright. |
| 23660931 | Nguyễn Trần Phúc Khang | Data Engineer Lead | Chuẩn hóa dữ liệu thô, hợp nhất các nguồn và quản lý dữ liệu dự phòng. |
| 2301095 | Lê Quang Huy | Data Analyst | Làm sạch dữ liệu, xử lý missing values, lọc tin rác và tin có dấu hiệu ngáo giá. |
| 24712541 | Trương Đình Thuyết | Data Analyst | Trích xuất đặc trưng như quận/phường, loại vị trí mặt tiền/hẻm và thực hiện EDA. |
| 24740531 | Nguyễn Thị Phương Nhung | ML Engineer | Chuẩn bị và huấn luyện các mô hình Regression, Random Forest, XGBoost; đánh giá bằng R2, MAE và RMSE. |
| 24630171 | Dương Xuân Tiến | Business Analyst / PM | Theo dõi tiến độ, xây dựng dashboard, tổng hợp báo cáo và chuẩn bị thuyết trình. |

## Cách nhóm phối hợp

Nhóm chia công việc theo chuỗi dữ liệu. Nhiệm vụ được bàn giao theo thứ tự từ thu thập, chuẩn hóa, làm sạch, phân tích đến mô hình hóa. Mỗi phần đều có một người phụ trách chính và ít nhất một thành viên khác kiểm tra trước khi chuyển sang bước tiếp theo.

Nhóm dùng một thư mục chung với nguyên tắc không sửa trực tiếp dữ liệu raw. Người phụ trách chỉ ghi kết quả vào thư mục `processed`, kèm notebook hoặc ghi chú để người khác có thể chạy lại và kiểm tra cách xử lý. Khi có thay đổi ảnh hưởng đến dữ liệu hoặc biểu đồ, nhóm trao đổi trong buổi review và cập nhật lại tài liệu thay vì sửa âm thầm.

## Kế hoạch làm việc trong 9 tuần

| Giai đoạn | Người phụ trách | Công việc và đầu ra | Kiểm tra chéo |
|---|---|---|---|
| Tuần 1 | Dương Xuân Tiến, cả nhóm | Chốt câu hỏi nghiên cứu, phạm vi dữ liệu và kế hoạch thực hiện. | Cả nhóm thống nhất câu hỏi và tiêu chí dữ liệu trước khi thu thập. |
| Tuần 2 | Trần Thị Yến Nhi | Kiểm tra `robots.txt`, thử kết nối CafeLand và xác định cấu trúc trang. | Nguyễn Trần Phúc Khang kiểm tra URL, selector và khả năng lưu lại dữ liệu. |
| Tuần 3 | Trần Thị Yến Nhi | Chạy crawler, thu thập dữ liệu raw và lưu checkpoint. | Nguyễn Trần Phúc Khang kiểm tra số dòng, cột bắt buộc và dữ liệu trùng. |
| Tuần 4 | Nguyễn Trần Phúc Khang | Chuẩn hóa định dạng giá, diện tích, ngày đăng và hợp nhất dữ liệu. | Lê Quang Huy kiểm tra một số bản ghi mẫu trước và sau chuẩn hóa. |
| Tuần 5 | Lê Quang Huy | Xử lý missing values, tin rác, bản ghi trùng và outlier giá/m2. | Trương Đình Thuyết kiểm tra các ngưỡng lọc và các tin bị gắn cờ. |
| Tuần 6 | Trương Đình Thuyết | Tạo đặc trưng khu vực, loại hình, mặt tiền/hẻm và thực hiện EDA. | Dương Xuân Tiến góp ý cách trình bày biểu đồ theo câu hỏi kinh doanh. |
| Tuần 7 | Trương Đình Thuyết, Dương Xuân Tiến | Hoàn thiện bộ biểu đồ, insight và dashboard/ảnh minh họa. | Cả nhóm review tiêu đề, đơn vị, nhãn trục và khả năng đọc biểu đồ. |
| Tuần 8 | Nguyễn Thị Phương Nhung | Chuẩn bị dữ liệu cho mô hình Regression, Random Forest và XGBoost. | Nguyễn Trần Phúc Khang kiểm tra rò rỉ dữ liệu và cách chia train/test. |
| Tuần 9 | Dương Xuân Tiến, cả nhóm | Tổng hợp báo cáo, kiểm tra file nộp và chuẩn bị thuyết trình. | Mỗi thành viên đọc lại phần liên quan và xác nhận kết quả cuối. |

## Nhật ký phản hồi và điều chỉnh

| Giai đoạn review | Người góp ý | Phản hồi | Điều chỉnh của nhóm | Kết quả |
|---|---|---|---|---|
| Sau bước chuẩn hóa | Lê Quang Huy, Trương Đình Thuyết | Dữ liệu raw cần được giữ nguyên để có thể làm lại khi quy tắc thay đổi. | Tách rõ `data/raw` và `data/processed`, không ghi đè file gốc. | Có file cleaned riêng và notebook chạy lại được. |
| Sau bước làm sạch | Nguyễn Trần Phúc Khang | Không nên xóa tất cả dòng thiếu một cách máy móc; cần phân biệt `Thương lượng` với lỗi dữ liệu. | Nhánh EDA dùng median theo loại hình; nhánh giá nghiêm ngặt giữ audit và loại dòng không thể tính giá/m2. | Có `cleaning_notes.md`, `cleaning_report.csv` và phân tích độ nhạy. |
| Sau bản EDA đầu tiên | Dương Xuân Tiến, Nguyễn Thị Phương Nhung | Biểu đồ cần trả lời câu hỏi nghiên cứu và có liên hệ với mô hình Bài 4. | Bổ sung giá/m2, phân khúc giá, insight dưới từng biểu đồ và treemap Plotly. | Bộ biểu đồ có storytelling và feature engineering rõ hơn. |
| Review trước khi nộp | Cả nhóm | Cần kiểm tra lại file output, đơn vị, tên cột và lỗi khi chạy notebook từ đầu. | Chạy kiểm tra cú pháp, kiểm tra assert dữ liệu sạch và rà soát cấu trúc thư mục. | Hoàn thiện checklist trong `rubric_assessment.md`. |

## Trách nhiệm cá nhân khi nộp bài

Mỗi thành viên chịu trách nhiệm giải thích phần mình phụ trách trong buổi thuyết trình. Người phụ trách chính không có nghĩa là làm một mình; thành viên kiểm tra chéo phải hiểu đủ kết quả để phát hiện lỗi và hỗ trợ khi cần. Nhóm cần đối chiếu lại ngày và nội dung trong bảng trên với lịch làm việc thực tế trước khi nộp.