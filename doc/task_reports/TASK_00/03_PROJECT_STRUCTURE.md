# 03 — BÁO CÁO CẤU TRÚC THƯ MỤC DỰ ÁN

## 1. Cấu trúc thư mục thực tế tại `D:\olist-delivery-delay-risk-analysis`

```text
olist-delivery-delay-risk-analysis/
├── .git/                           # Metadata Git có sẵn (được bảo toàn)
├── .venv/                          # Môi trường ảo Python riêng (Python 3.12.0rc3)
├── data/
│   ├── raw_data/                   # Dữ liệu gốc Olist (Pending - TASK 01)
│   ├── interim/                    # Dữ liệu tích hợp cấp order_id (Pending - TASK 02)
│   ├── processed/                  # Dữ liệu đặc trưng đã xử lý (Pending - TASK 04)
│   └── metadata/                   # Schema, Data Card, Data Dictionary (Pending - TASK 01/02)
├── src/
│   ├── __init__.py
│   ├── data_ingestion/             # Đọc & kiểm kê dữ liệu (Pending)
│   ├── preprocessing/              # Làm sạch & biến đổi dữ liệu (Pending)
│   ├── eda/                        # Khám phá dữ liệu (Pending)
│   ├── feature_engineering/        # Tạo đặc trưng & kiểm soát leakage (Pending)
│   ├── training/                   # Huấn luyện & tuning mô hình (Pending)
│   ├── evaluation/                 # Đánh giá, lỗi, độ nhạy, ablation (Pending)
│   ├── business_analysis/          # Phân tích nghiệp vụ thống kê (Pending)
│   ├── explainability/             # SHAP & giải thích mô hình (Pending)
│   ├── inference/                  # Suy luận đơn lẻ & hàng loạt (Pending)
│   └── utils/
│       ├── __init__.py
│       ├── paths.py                # Quản lý đường dẫn động bằng pathlib
│       └── config_loader.py        # Nạp cấu hình YAML trung tâm
├── app/
│   ├── pages/                      # 4 trang Streamlit (Pending - TASK 11)
│   ├── components/                 # Thành phần UI tái sử dụng (Pending - TASK 11)
│   └── utils/                      # Hỗ trợ giao diện & cache (Pending - TASK 11)
├── models/
│   ├── baseline/                   # Dummy Classifier (Pending - TASK 06)
│   ├── trained/                    # 4 mô hình ứng viên (Pending - TASK 07)
│   └── main_model/                 # Mô hình chính & pipeline (Pending - TASK 08)
├── artifacts/
│   ├── metrics/                    # Bảng chỉ số đánh giá (Pending)
│   ├── predictions/                # Dự đoán trên Val/Test (Pending)
│   ├── tuning/                     # Kết quả tinh chỉnh siêu tham số (Pending)
│   ├── figures/                    # Biểu đồ PNG (Pending)
│   ├── tables/                     # Bảng tổng hợp CSV/XLSX (Pending)
│   ├── error_analysis/             # Kết quả phân tích lỗi (Pending)
│   ├── sensitivity/                # Kết quả độ nhạy, ablation, what-if (Pending)
│   ├── explainability/             # Kết quả SHAP (Pending)
│   └── business_insights/          # Insight nghiệp vụ có kiểm chứng (Pending)
├── configs/
│   ├── project_config.yaml
│   ├── experiment_config.yaml
│   └── model_config.yaml
├── notebooks/                      # Notebook phân tích (Pending)
├── tests/
│   └── test_project_foundation.py  # Kiểm thử nền tảng TASK 00
├── doc/
│   ├── requirements/
│   │   ├── PROJECT_REQUIREMENTS_V1.1.md
│   │   ├── REQUIREMENTS_TRACEABILITY_MATRIX.csv
│   │   ├── WORKING_RULES.md
│   │   ├── PROJECT_ROADMAP.md
│   │   └── PROJECT_STATUS.csv
│   ├── task_reports/
│   │   └── TASK_00/
│   ├── references/                 # Tài liệu tham khảo APA 7th (Pending)
│   └── logs/
│       ├── AI_USE_LOG.csv
│       ├── CONTRIBUTION_LOG.csv
│       └── DECISION_LOG.md
├── submission/                     # Đóng gói nộp bài cuối kỳ (Pending - TASK 14)
├── .gitignore
├── main.py                         # Entry point kiểm tra nền tảng TASK 00
├── README.md
├── requirements.txt                # Danh sách 19 thư viện cốt lõi ghim phiên bản chính xác
└── requirements-lock.txt           # Toàn bộ dependency tree từ pip freeze
```

## 2. Các quyết định kỹ thuật so với cấu trúc gợi ý

- **`__init__.py` tối giản:** Chỉ tạo `__init__.py` tại `src/` và `src/utils/` nơi hiện đã có mã nguồn thực sự (`paths.py`, `config_loader.py`). Các thư mục con còn lại của `src/` và `app/` giữ trống để tránh tạo file mẫu vô nghĩa, sẽ bổ sung `__init__.py` khi triển khai module tương ứng ở các task sau.
- **Bổ sung `requirements-lock.txt`:** Ngoài `requirements.txt` chứa 19 thư viện cốt lõi được ghim phiên bản, bổ sung `requirements-lock.txt` xuất từ `pip freeze` nhằm đảm bảo tái lập đầy đủ toàn bộ cây phụ thuộc (đúng theo tùy chọn cho phép của TASK 00.3).
