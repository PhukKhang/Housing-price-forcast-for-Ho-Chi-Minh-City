# ĐỒ ÁN FINAL PROJECT: LẬP TRÌNH PHÂN TÍCH DỮ LIỆU (420301410501)
## DỰ ĐOÁN GIÁ NHÀ Ở TẠI TP.HCM TỪ DỮ LIỆU CAFELAND.VN

Đồ án thực hiện quy trình phân tích dữ liệu bất động sản từ thu thập, chuẩn hóa, làm sạch, EDA đến xây dựng mô hình hồi quy dự đoán giá rao bán.

> **Phạm vi:** Dữ liệu là giá rao bán trên CafeLand, không phải giá giao dịch đã xác nhận. Kết quả mô hình chỉ phản ánh tập dữ liệu hiện có, không đại diện cho toàn bộ thị trường TP.HCM.

## Tiến độ dự án

| Hạng mục | Trạng thái | Kết quả hiện có |
|---|---|---|
| Thu thập dữ liệu | Hoàn thành | Bộ dữ liệu gốc có 10.532 tin và 12 cột. File raw hiện không được commit lên GitHub; xem mục [Tái lập quy trình](#tái-lập-quy-trình). |
| Chuẩn hóa | Hoàn thành | `cafeland_standardized.csv` có 10.532 dòng, 30 cột; có bản Parquet tương ứng. |
| Làm sạch | Hoàn thành | Nhánh EDA có 10.393 dòng, 35 cột; nhánh lọc nghiêm ngặt có 9.252 dòng, 35 cột. Chi tiết lý do lọc trong `reports/cleaning_report.csv`. |
| EDA và feature engineering | Hoàn thành | Notebook EDA, báo cáo, treemap và các biểu đồ đã được lưu. `cafeland_features.csv` có 10.393 dòng, 49 cột. |
| Mô hình hóa | Hoàn thành lần chạy hiện tại | Đã so sánh Linear Regression, Random Forest và XGBoost; chia Train/Test 80/20, đánh giá thêm bằng 5-fold cross-validation trên Train. |
| Báo cáo và thuyết trình | Hoàn thành | Đã có báo cáo tại `bao_cao/BaocaoDAP.pdf`, slide tại `bao_cao/slide_DAP.pptx`, cùng tài liệu EDA, cleaning, rubric và peer review. |

### Kết quả mô hình

Các chỉ số dưới đây được ghi trong notebook mô hình hóa; đơn vị MAE/RMSE là tỷ VNĐ.

**Tập Test (20%):**

| Mô hình | R² | MAE | RMSE |
|---|---:|---:|---:|
| Linear Regression | 0.5917 | 4.5100 | 6.3197 |
| Random Forest | 0.6224 | **3.9747** | 6.0770 |
| XGBoost | **0.6319** | 3.9818 | **6.0000** |

Theo quy tắc ưu tiên MAE → RMSE → R² trong notebook, **Random Forest được chọn** vì có MAE thấp nhất trên Test. XGBoost có R² cao nhất và RMSE thấp nhất.

**5-fold cross-validation trên Train:**

| Mô hình | R² trung bình | MAE trung bình | RMSE trung bình |
|---|---:|---:|---:|
| Linear Regression | 0.5742 | 4.5153 | 6.3786 |
| Random Forest | 0.6033 | 4.0319 | 6.1579 |
| XGBoost | **0.6227** | **3.9847** | **6.0049** |

Pipeline mô hình dùng các đặc trưng số, phân loại và văn bản; văn bản được xử lý bằng TF-IDF và TruncatedSVD. Các bước tiền xử lý được đặt trong pipeline để học trên tập Train, tránh rò rỉ thông tin sang Test.

## Nhóm thực hiện

| STT | MSSV | Họ và tên | Vai trò | Nhiệm vụ chính trong dự án |
|:---:|:---:|:---|:---:|:---|
| 1 | **23660931** | **Nguyễn Trần Phúc Khang** | **Data Engineer (Lead)** | Chuẩn hóa định dạng dữ liệu thô, quản lý cấu trúc lưu trữ đa định dạng (CSV, Parquet) và từ điển dữ liệu. |
| 2 | 24675011 | Trần Thị Yến Nhi | Data Engineer | Khảo sát `robots.txt`, xây dựng pipeline cào dữ liệu Playwright từ `nhadat.cafeland.vn`. |
| 3 | 23001095 | Lê Quang Huy | Data Analyst | Làm sạch dữ liệu, phân tích cơ chế khuyết thiếu (MCAR/MAR/MNAR), xử lý outlier bằng IQR/Winsorization. |
| 4 | 24712541 | Trương Đình Thuyết | Data Analyst | Bóc tách đặc trưng (loại hình, phân khúc), xây dựng bộ biểu đồ phân tích EDA tĩnh và tương tác. |
| 5 | 24740531 | Nguyễn Thị Phương Nhung | ML Engineer | Chuẩn bị dữ liệu mô hình hóa, huấn luyện và đánh giá Linear Regression, Random Forest và XGBoost. |
| 6 | 24630171 | Dương Xuân Tiến | Business Analyst / PM | Quản lý tiến độ, trích xuất insight kinh doanh, xây dựng Dashboard và tổng hợp báo cáo. |

## Cấu trúc dự án

```text
.
├── bao_cao/
│   ├── BaocaoDAP.pdf
│   └── slide_DAP.pptx
├── data/
│   ├── du_phong/data_kaggle.xlsx
│   └── processed/
│       ├── cafeland_standardized.csv
│       ├── cafeland_standardized.parquet
│       ├── cafeland_cleaned.csv
│       ├── cafeland_cleaned_filtered.csv
│       └── cafeland_features.csv
├── docs/                 # Đề cương, phân công, từ điển dữ liệu và ghi chú EDA
├── images/               # Biểu đồ xuất từ các notebook
├── notebooks/             # Các bước chuẩn hóa, làm sạch, EDA và modeling
├── reports/               # Báo cáo EDA, cleaning, rubric và peer review
├── src/
│   ├── scraper/           # Module thu thập và parse dữ liệu CafeLand
│   ├── cleaning.py
│   ├── config.py
│   ├── data_loader.py
│   ├── features.py
│   ├── modeling.py
│   └── visualization.py
├── requirements.txt
└── run_pipeline.py        # Chạy lần lượt notebook step02 đến step05
```

## Cài đặt

Khuyến nghị Python 3.11 trở lên:

```bash
python -m venv .venv
```

Kích hoạt môi trường ảo theo hệ điều hành, sau đó cài thư viện:

```bash
python -m pip install -r requirements.txt
```

Nếu chạy scraper, cài thêm trình duyệt Chromium cho Playwright:

```bash
playwright install chromium
```

## Tái lập quy trình

Các notebook chính:

1. [Chuẩn hóa dữ liệu](notebooks/step02_Standardized.ipynb)
2. [Làm sạch và kiểm định chất lượng](notebooks/step03_Cleaning_CafeLand.ipynb)
3. [EDA và feature engineering](notebooks/step04_EDA_CafeLand.ipynb)
4. [Mô hình hóa và đánh giá](notebooks/step05_Modeling_CafeLand_.ipynb)

Để chạy toàn bộ notebook theo thứ tự:

```bash
python run_pipeline.py
```

**Dữ liệu đầu vào:** `data/raw/cafeland_raw.csv` hiện bị loại khỏi Git theo `.gitignore` và không có trong bản clone GitHub. Trước khi chạy từ đầu, cần cung cấp file này tại đúng đường dẫn hoặc thu thập lại bằng scraper. Các file trong `data/processed/` là kết quả đã lưu để xem và đối chiếu; chạy lại pipeline có thể ghi đè các đầu ra và notebook.

Có thể kiểm tra scraper trước khi thu thập:

```bash
python src/scraper/run_all.py --check
python src/scraper/run_all.py --test-parse
```

Xem [hướng dẫn scraper](src/scraper/README.md) để biết các bước thu thập. Khi chạy thu thập trực tiếp, cần tuân thủ chính sách truy cập của website và cấu hình giới hạn tốc độ trong scraper.

## Kiểm tra trước khi phát hành

- Đối chiếu thông tin thành viên, ngày và minh chứng peer review với hồ sơ chính thức của nhóm.
- Nếu cần tái lập kết quả, chạy lại notebook trong môi trường sạch sau khi cung cấp dữ liệu raw như hướng dẫn ở trên.

## Liêm chính học thuật

Các công cụ hỗ trợ lập trình/AI được dùng như trợ lý kỹ thuật. Nhóm cần tự kiểm tra, hiểu và chịu trách nhiệm về dữ liệu, phương pháp, kết quả cũng như nội dung báo cáo trước khi nộp.
