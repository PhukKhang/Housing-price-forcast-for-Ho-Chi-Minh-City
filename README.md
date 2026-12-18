# ĐỒ ÁN FINAL PROJECT: LẬP TRÌNH PHÂN TÍCH DỮ LIỆU (420301410501)
## CASE STUDY: DỰ ĐOÁN GIÁ NHÀ Ở TẠI TP.HCM DỰA TRÊN DỮ LIỆU CAFELAND.VN

---

## 1. Giới thiệu Đề tài
Dự án phân tích và xây dựng mô hình dự đoán giá bất động sản nhà ở tại khu vực TP.HCM dựa trên dữ liệu thu thập thực tế từ nền tảng **CafeLand.vn** (nhadat.cafeland.vn). Đồ án bao phủ toàn bộ quy trình phân tích dữ liệu đầu cuối (*End-to-End Data Analysis Portfolio Project*):
$$\text{Business Question} \longrightarrow \text{Data Acquisition} \longrightarrow \text{Data Quality} \longrightarrow \text{EDA} \longrightarrow \text{Visualization} \longrightarrow \text{Analysis / Model} \longrightarrow \text{Insights} \longrightarrow \text{Recommendations}$$

---

## 2. Tiến độ hiện tại

| Hạng mục | Trạng thái | Kết quả hiện có |
|---|---|---|
| Thu thập dữ liệu CafeLand | Hoàn thành | Có dữ liệu raw, snapshot kiểm thử, `robots.txt` và danh sách seed URL. |
| Chuẩn hóa dữ liệu | Hoàn thành | Tạo bộ dữ liệu chuẩn hóa 30 cột (CSV/Parquet), giữ `text_full` + 6 cờ ngữ cảnh và loại bỏ trường `poster_name`. |
| Làm sạch và kiểm định chất lượng | Hoàn thành | Kế thừa `cafeland_standardized.csv`; có hai nhánh cleaned/filtered, xử lý missing, duplicate và outlier bằng IQR/Winsorization. |
| EDA và trực quan hóa | Hoàn thành | Có notebook EDA theo 9 loại hình BĐS, các biểu đồ phân tích, treemap và xuất bộ 49 đặc trưng cho Machine Learning. |
| Mô hình hóa | Hoàn thành lần chạy hiện tại | Đã so sánh Linear Regression, Random Forest và XGBoost với đầy đủ đặc trưng cấu trúc, cờ ngữ cảnh và TF-IDF + SVD (`text_full`); có residual analysis và 5-fold cross-validation. |
| Báo cáo và kiểm tra trước khi nộp | Đang hoàn thiện | Đã có báo cáo EDA, cleaning, rubric và peer review; cần rà soát lần cuối thông tin nhóm, minh chứng kết quả và định dạng nộp bài. |

### Kết quả modeling hiện tại

Notebook [**`notebooks/step05_Modeling_CafeLand_.ipynb`**](notebooks/step05_Modeling_CafeLand_.ipynb) sử dụng `cafeland_features.csv` (35 đặc trưng đầu vào gồm diện tích, kết cấu, vị trí, pháp lý, 9 nhóm loại hình, các cờ ngữ cảnh và `text_full` qua TF-IDF + TruncatedSVD) để dự đoán `price_billion` (tỷ VNĐ). Kết quả 5-fold cross-validation trên tập Train:

| Mô hình | CV R² trung bình | CV MAE trung bình (tỷ VNĐ) | CV RMSE trung bình (tỷ VNĐ) |
|---|---:|---:|---:|
| Linear Regression | 0.5742 | 4.5154 | 6.3786 |
| Random Forest | 0.6033 | 4.0319 | 6.1579 |
| XGBoost | **0.6227** | **3.9847** | **6.0049** |

Trên cả tập Train (5-fold CV) và tập Test (`R² = 0.6319`, `MAE = 3.9818`, `RMSE = 6.0000`), **XGBoost** hiện đạt kết quả tốt nhất trên cả ba thang đo (R², MAE, RMSE). Đây là kết quả trên dữ liệu hiện tại, không đại diện cho giá giao dịch thực tế của toàn bộ thị trường.

## 3. Danh sách Thành viên & Phân công Nhiệm vụ

| STT | MSSV | Họ và tên | Vai trò | Nhiệm vụ chính trong dự án |
|:---:|:---:|:---|:---:|:---|
| 1 | **23660931** | **Nguyễn Trần Phúc Khang** | **Data Engineer (Lead)** | Chuẩn hóa định dạng dữ liệu thô, quản lý cấu trúc lưu trữ đa định dạng (CSV, Parquet) và từ điển dữ liệu. |
| 2 | 24675011 | Trần Thị Yến Nhi | Data Engineer | Khảo sát `robots.txt`, xây dựng pipeline cào dữ liệu Playwright từ `nhadat.cafeland.vn`. |
| 3 | 2301095 | Lê Quang Huy | Data Analyst | Làm sạch dữ liệu, phân tích cơ chế khuyết thiếu (MCAR/MAR/MNAR), xử lý outlier bằng IQR/Winsorization. |
| 4 | 24712541 | Trương Đình Thuyết | Data Analyst | Bóc tách đặc trưng (loại hình, phân khúc), xây dựng bộ biểu đồ phân tích EDA tĩnh và tương tác. |
| 5 | 24740531 | Nguyễn Thị Phương Nhung | ML Engineer | Chuẩn bị dữ liệu mô hình hóa, huấn luyện và đánh giá Linear Regression, Random Forest và XGBoost. |
| 6 | 24630171 | Dương Xuân Tiến | Business Analyst / PM | Quản lý tiến độ, trích xuất insight kinh doanh, xây dựng Dashboard và tổng hợp báo cáo. |

---

## 4. Cấu trúc Thư mục Dự án Chuẩn hóa (Data Science Repository)

```
Final_project/
├── data/
│   ├── raw/
│   │   └── cafeland_raw.csv                # Dữ liệu gốc thu thập từ CafeLand (10.532 dòng x 12 cột)
│   ├── processed/
│   │   ├── cafeland_standardized.csv        # Dữ liệu chuẩn hóa 30 cột (Bài tập 2)
│   │   ├── cafeland_standardized.parquet    # Dữ liệu chuẩn hóa định dạng Parquet (nén ~66%)
│   │   ├── cafeland_cleaned.csv             # Nhánh EDA điền median & winsorize IQR (10.393 dòng x 35 cột)
│   │   ├── cafeland_cleaned_filtered.csv    # Nhánh giá nghiêm ngặt loại bỏ outlier (9.252 dòng x 35 cột)
│   │   └── cafeland_features.csv            # Dữ liệu 49 đặc trưng phục vụ Machine Learning
│   ├── interim/
│   │   ├── debug_page.html                  # Snapshot trang HTML kiểm thử
│   │   ├── robots_snapshot.txt              # Snapshot chính sách robots.txt
│   │   └── seeds.txt                        # Danh sách URL hạt giống theo phường
│   └── du_phong/
│       └── data_kaggle.xlsx                 # Bản dữ liệu dự phòng/đối chiếu
├── docs/
│   ├── Projec_charter.docx                  # Đề cương chi tiết dự án (Bài tập 1)
│   ├── data_dictionary.md                   # Từ điển dữ liệu chi tiết cho 20 thuộc tính
│   ├── BangNhiemVu.docx                     # Bảng phân công chi tiết theo nhiệm vụ
│   └── cafeland-eda.txt                     # Cấu trúc ghi chú quy trình phân tích
├── images/                                  # Các biểu đồ PNG trích xuất từ step04 và step05
├── notebooks/
│   ├── step02_Standardized.ipynb            # Bài tập 2: Chuẩn hóa dữ liệu & Benchmark I/O
│   ├── step03_Cleaning_CafeLand.ipynb       # Bài tập 3: Làm sạch dữ liệu & Kiểm định chất lượng
│   ├── step04_EDA_CafeLand.ipynb            # Bài tập 3: Phân tích khám phá EDA & 11 Insights
│   └── step05_Modeling_CafeLand_.ipynb      # Bước 5: Huấn luyện và đánh giá mô hình
├── reports/
│   ├── EDA_report.pdf                       # Báo cáo tổng quan EDA xuất bản
│   ├── cleaning_notes.md                    # Tài liệu giải thích quyết định làm sạch theo từng biến
│   ├── cleaning_report.csv                  # Thống kê định lượng số dòng giữ lại và lý do loại bỏ
│   ├── peer_review_log.md                   # Nhật ký làm việc nhóm, kế hoạch 9 tuần & phản hồi chéo
│   ├── rubric_assessment.md                 # Bảng tự đánh giá đối chiếu Rubric điểm Xuất sắc
│   └── treemap_cafeland.png                 # Biểu đồ Treemap cơ cấu nguồn cung theo khu vực
├── src/
│   ├── __init__.py                          # Khai báo package Python
│   ├── config.py                            # Quản lý đường dẫn và hằng số toàn cục
│   ├── data_loader.py                       # Hàm đọc và ghi dữ liệu đa định dạng
│   ├── cleaning.py                          # Logic nghiệp vụ làm sạch dữ liệu
│   ├── features.py                          # Logic trích xuất đặc trưng chuyên sâu
│   ├── modeling.py                          # Logic tiền xử lý TF-IDF + SVD, huấn luyện & đánh giá mô hình
│   ├── visualization.py                     # Thư viện hàm trực quan hóa biểu đồ (tĩnh & tương tác)
│   └── scraper/                             # Module thu thập dữ liệu Playwright (LO1)
│       ├── README.md                        # Hướng dẫn chi tiết module scraper
│       ├── run_all.py                       # CLI Runner điều khiển cào dữ liệu
│       ├── cafeland_config.py               # Cấu hình tham số selector CSS & rate-limiting
│       ├── cafeland_parser.py               # Hàm bóc tách trang HTML
│       ├── cafeland_features.py             # Regex bóc tách thuộc tính BĐS
│       └── scripts/                         # Pipeline 7 bước thu thập tự động
├── LiThuyet/                                # Đề cương môn học, bài tập tuần và phiếu chấm điểm
├── BaoCao_DataScience_Final_v3.pdf          # Báo cáo tổng hợp đồ án
├── extract_images.py                        # Script trích xuất ảnh biểu đồ từ notebook
├── requirements.txt                         # Danh sách thư viện cần thiết
├── run_pipeline.py                          # Script chạy tự động toàn bộ notebook (step02 -> step05)
└── README.md                                # Tài liệu hướng dẫn tái lập dự án
```

---

## 5. Hướng dẫn Cài đặt & Vận hành Pipeline Tái lập

### Bước 1: Thiết lập môi trường Python
Khuyến nghị sử dụng Python 3.11+:
```bash
# 1. Cài đặt các thư viện phụ thuộc
pip install -r requirements.txt

# 2. Cài đặt trình duyệt Playwright (nếu chạy lại phần scraper)
playwright install chromium
```

### Bước 2: Thứ tự thực thi quy trình phân tích

1. **Thu thập dữ liệu (Data Acquisition - LO1):**
   ```bash
   # Kiểm tra robots.txt và selector
   python src/scraper/run_all.py --check
   python src/scraper/run_all.py --test-parse
   # Chạy thu thập dữ liệu (đã có sẵn file data/raw/cafeland_raw.csv)
   python src/scraper/scripts/step6_run_scraper.py
   ```

2. **Chuẩn hóa & Benchmark lưu trữ (Bài tập 2 - LO2, LO3):**
   * Mở và thực thi [**`notebooks/step02_Standardized.ipynb`**](notebooks/step02_Standardized.ipynb).
   * Đầu ra: Lưu [**`data/processed/cafeland_standardized.csv`**](data/processed/cafeland_standardized.csv) (30 cột) và [**`data/processed/cafeland_standardized.parquet`**](data/processed/cafeland_standardized.parquet).

3. **Làm sạch & Kiểm định giả định (Bài tập 3 - LO4):**
   * Mở và thực thi [**`notebooks/step03_Cleaning_CafeLand.ipynb`**](notebooks/step03_Cleaning_CafeLand.ipynb) (đọc từ `cafeland_standardized.csv`).
   * Đầu ra: Lưu bản filtered sạch [**`data/processed/cafeland_cleaned_filtered.csv`**](data/processed/cafeland_cleaned_filtered.csv) và báo cáo loại bỏ [**`reports/cleaning_report.csv`**](reports/cleaning_report.csv).

4. **Phân tích Khám phá & Trực quan hóa (Bài tập 3 - LO5):**
   * Mở và thực thi [**`notebooks/step04_EDA_CafeLand.ipynb`**](notebooks/step04_EDA_CafeLand.ipynb) (sử dụng dữ liệu chuẩn hóa từ `step02`).
   * Trình bày 11 biểu đồ chuyên nghiệp, xuất biểu đồ tương tác Plotly Treemap và lưu tập đặc trưng [**`data/processed/cafeland_features.csv`**](data/processed/cafeland_features.csv) (49 cột).

5. **Mô hình hóa:**
   * Mở và thực thi [**`notebooks/step05_Modeling_CafeLand_.ipynb`**](notebooks/step05_Modeling_CafeLand_.ipynb).
   * Đầu vào: [**`data/processed/cafeland_features.csv`**](data/processed/cafeland_features.csv).
   * Mục tiêu: dự đoán `price_billion` bằng Linear Regression, Random Forest và XGBoost (kết hợp đặc trưng cấu trúc, cờ ngữ cảnh và TF-IDF + SVD trên `text_full`).
   * Đánh giá: R², MAE, RMSE trên tập Test và 5-fold cross-validation trên tập Train.

*(Hoặc chạy tự động toàn bộ bước 2–5 bằng một lệnh: `python run_pipeline.py`)*

---

## 6. Các hạng mục cần hoàn thiện trước khi nộp

- [ ] Rà soát tên thành viên, MSSV, phân công và ngày tháng theo thông tin chính thức của nhóm.
- [ ] Kiểm tra lại toàn bộ notebook bằng cách chạy từ đầu trong môi trường sạch (`python run_pipeline.py`).
- [ ] Bổ sung hoặc liên kết báo cáo riêng cho phần modeling nếu yêu cầu nộp báo cáo tách biệt.
- [x] Kiểm tra các file đầu ra, biểu đồ, đơn vị đo và đường dẫn tương đối trước khi đóng gói.
- [x] Đối chiếu các kết quả trong README với lần chạy cuối cùng của notebook.

## 7. Khai báo Liêm chính Học thuật & Sử dụng Công cụ AI
* Dự án tuân thủ đầy đủ quy chế liêm chính học thuật của Nhà trường và hướng dẫn tại Mục IV đề cương Final Project.
* Các công cụ AI (GitHub Copilot, Gemini) được sử dụng đúng mục đích trợ lý: gợi ý cú pháp, hỗ trợ chuẩn hóa biểu thức chính quy (Regex) và tối ưu hóa câu lệnh xử lý vectorization.
* Toàn bộ thành viên trong nhóm hiểu rõ bản chất của mã nguồn, có khả năng giải thích và biện luận độc lập mọi quyết định kỹ thuật trong buổi vấn đáp bảo vệ đồ án.
