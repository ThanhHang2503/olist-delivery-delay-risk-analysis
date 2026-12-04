# Phân Tích Ảnh Hưởng Của Độ Trễ Giao Hàng Đến Rủi Ro Hoàn Trả Đơn Hàng Trong Thương Mại Điện Tử

**Tên tiếng Anh:** Delivery Delay & Return Risk Analysis

- **Sinh viên thực hiện:** Bùi Thị Thanh Hằng (`3123410100` — Lớp `DCT1232`)
- **Repository:** `https://github.com/ThanhHang2503/olist-delivery-delay-risk-analysis` (`Public`, nhánh chính `main`)
- **Ngôn ngữ chính:** Python
- **Giao diện dự kiến:** Streamlit (4 trang chính, tiếng Việt)

---

## 1. Mục tiêu đề tài

Dự án nhằm phân tích ảnh hưởng của độ trễ giao hàng cùng các yếu tố vận chuyển, sản phẩm, người bán, khu vực và thời gian đến rủi ro trải nghiệm tiêu cực của khách hàng trong thương mại điện tử trên bộ dữ liệu công khai Olist, từ đó xây dựng quy trình học máy minh bạch, chống rò rỉ dữ liệu và ứng dụng Streamlit hỗ trợ phân tích nghiệp vụ và đánh giá rủi ro đơn hàng.

## 2. Dataset và phạm vi dự án

- **Dataset:** Brazilian E-Commerce Public Dataset by Olist (`olistbr/brazilian-ecommerce`, Version `2`, giấy phép `CC BY-NC-SA 4.0`).
- **Quy mô thực tế đã kiểm kê (TASK 01 & đối soát W06 ở TASK 02):** `9` bảng CSV, tổng `1,550,922` bản ghi (`126,186,995` bytes = `126.1870 MB` / `120.3413 MiB`), trong đó bảng trung tâm `olist_orders_dataset.csv` có `99,441` đơn hàng (`2016-09-04` đến `2018-10-17`).
- **Đơn vị quan sát:** `order_id`.
- **Target đại diện:** Tín hiệu trải nghiệm tiêu cực của khách hàng (`review_score <= 2` là lớp dương; `review_score > 2` là lớp âm). Đơn không có đánh giá (`768` đơn) và đơn bị hủy (`625` đơn) được tách riêng để phân tích, không tự gán nhãn hoàn trả thực tế.
- **Phạm vi kỹ thuật:** Xây dựng hoàn toàn mới bằng Python và Streamlit; chạy cục bộ trên CPU (`n_jobs=4`, `seed=42`); không sử dụng dịch vụ trả phí, không dùng Power BI, không tách riêng Frontend/Backend/Database và không tích hợp LLM/chatbot để tạo insight.

## 3. Các mô hình dự kiến (Planned / Pending)

| Vai trò | Mô hình | Trạng thái |
|---|---|---|
| Baseline | Dummy Classifier | Completed (TASK 06 — `dummy_prior`) |
| Ứng viên 1 | Logistic Regression | Evaluated on Test A/B (TASK 08 — Candidate) |
| Ứng viên 2 | Decision Tree | Evaluated on Test A/B (TASK 08 — Candidate) |
| **Main Model** | **Random Forest (`feature_set_a`, After-Tuning)** | **Locked & Verified (TASK 08 — `RAND_A_19_4a7180`, Opt Thr=`0.1548`)** |
| Ứng viên 4 | LightGBM | Evaluated on Test A/B (TASK 08 — Candidate) |

> Tập `Test` (`14,171` đơn) đã được mở có kiểm soát 2 pha sau khi niêm phong `PRE_TEST_LOCK_MANIFEST.sha256` tại `TASK 08`; `Main Model Test AP = 0.171554` (`#1/17`), `ROC-AUC = 0.585716`, `Brier = 0.085264`, `Opt F1+ = 0.216435`.

## 4. Cấu trúc thư mục

```text
olist-delivery-delay-risk-analysis/
├── data/               # raw_data/ (9 CSV gốc - loại trừ Git), interim/, processed/ (loại trừ Git), metadata/
├── src/                # utils/, data_ingestion/, preprocessing/, business_analysis/, eda/, feature_engineering/, training/, evaluation/, analysis/, experiments/, explainability/, business/, inference/
├── app/                # Ứng dụng Streamlit 4 trang (Pending - TASK 11)
├── models/             # baseline/, trained/, main_model/, experiments/ (file .joblib loại trừ khỏi Git)
├── artifacts/          # tables/, figures/, metrics/, predictions/, tuning/, preprocessing/, error_analysis/, sensitivity/, drift/, business/, whatif/, explainability/, dashboard_handoff/
├── configs/            # Cấu hình YAML trung tâm (V2.1)
├── notebooks/          # Notebook khám phá dữ liệu (nếu cần)
├── tests/              # Bộ kiểm thử pytest (TASK 00–10)
├── doc/                # requirements/ (V1.1..V2.1), task_reports/ (TASK_00..10), references/, logs/, experiments/
├── submission/         # Đóng gói sản phẩm nộp bài (Pending - TASK 14)
├── .venv/              # Môi trường ảo Python riêng cho dự án
├── .gitignore
├── main.py             # Entry point kiểm tra nền tảng (TASK 00)
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

## 5. Thiết lập và kiểm tra môi trường

### Tạo và kích hoạt môi trường ảo (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Cài đặt thư viện
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5.3 Tài nguyên & artifacts loại trừ khỏi GitHub (Git Baseline `20bbe40`)
Để giữ repository Public gọn nhẹ, tuân thủ giấy phép dữ liệu Olist (`CC BY-NC-SA 4.0`) và tránh vượt giới hạn tệp lớn trên GitHub, các nhóm tệp sau bị loại trừ qua `.gitignore` (nhưng được lưu đầy đủ trên máy local và có thể tái tạo bằng CLI):
- **Môi trường & cache:** `.venv/`, `__pycache__/`, `.pytest_cache/` (tái tạo bằng `python -m venv .venv` và `pip install -r requirements.txt`).
- **Dữ liệu thô & trung gian/model-ready:** `data/raw_data/*.csv`, `data/interim/*.parquet|*.csv`, `data/processed/*.parquet`, `data/processed/splits/*.parquet` (tái tải và tái tạo từ Kaggle qua `src.data_ingestion.run_audit` -> `src.preprocessing.run_integration` -> `src.feature_engineering.run_feature_engineering` -> `src.training.run_experimental_setup`).
- **Mô hình nhị phân & preprocessor lớn:** `models/**/*.joblib`, `artifacts/preprocessing/*.joblib`, cùng các bảng dự đoán/CV cache `.parquet` có dung lượng lớn (tái tạo qua `run_baseline`, `run_model_training`, `run_final_evaluation`, trong đó Main Model gói 14 tệp tại `models/main_model/main_model.joblib` có SHA-256 bất biến `8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c` và `threshold = 0.1547673640213468`).

### Chạy kiểm tra nền tảng (TASK 00)
```powershell
.\.venv\Scripts\python.exe main.py
```

### Chạy thu thập và kiểm toán dữ liệu (TASK 01)
```powershell
# Chạy đầy đủ (tải nếu thiếu + kiểm toán + sinh metadata/ERD)
.\.venv\Scripts\python.exe -m src.data_ingestion.run_audit

# Hoặc chạy kiểm toán offline khi dữ liệu thô đã có sẵn tại data/raw_data/
.\.venv\Scripts\python.exe -m src.data_ingestion.run_audit --skip-download
```

### Chạy tích hợp và làm sạch dữ liệu cấp order_id (TASK 02)
```powershell
# Chạy đầy đủ (gồm đối soát raw + chạy lại audit TASK 01 + tích hợp + metadata)
.\.venv\Scripts\python.exe -m src.preprocessing.run_integration

# Hoặc bỏ qua bước chạy lại audit TASK 01
.\.venv\Scripts\python.exe -m src.preprocessing.run_integration --skip-revalidation
```

### Chạy EDA & Business Analytics (TASK 03)
```powershell
.\.venv\Scripts\python.exe -m src.eda.run_eda
```

### Chạy Feature Engineering, Target & Point-in-Time Validation (TASK 04)
```powershell
.\.venv\Scripts\python.exe -m src.feature_engineering.run_feature_engineering
```

### Chạy Thiết lập Thực nghiệm, Temporal Split T1 & Preprocessing Pipelines (TASK 05)
```powershell
.\.venv\Scripts\python.exe -m src.training.run_experimental_setup
```

### Chạy Baseline Dummy Classifier & Shared Evaluation Framework (TASK 06)
```powershell
.\.venv\Scripts\python.exe -m src.training.run_baseline
```

### Chạy Huấn luyện & Tinh chỉnh 4 mô hình (TASK 07)
```powershell
# Chạy toàn bộ từ đầu hoặc từng stage với hỗ trợ resume:
.\.venv\Scripts\python.exe -m src.training.run_model_training --stage all
# Hoặc chạy từng bước riêng (preflight / benchmark / before-tuning / tuning / after-tuning / evaluation):
.\.venv\Scripts\python.exe -m src.training.run_model_training --stage tuning --family logistic_regression
```

### Chạy Pre-Test Lock, Controlled Ablation & Đánh giá Test có kiểm soát (TASK 08)
```powershell
.\.venv\Scripts\python.exe -m src.evaluation.run_final_evaluation --stage preflight
.\.venv\Scripts\python.exe -m src.evaluation.run_final_evaluation --stage lock-main-model
.\.venv\Scripts\python.exe -m src.evaluation.run_final_evaluation --stage prepare-ablation
.\.venv\Scripts\python.exe -m src.evaluation.run_final_evaluation --stage lock-experiment
.\.venv\Scripts\python.exe -m src.evaluation.run_final_evaluation --stage all_post_lock
```

### Chạy Phân tích Lỗi, Độ nhạy, Controlled Ablation & Paired Bootstrap (TASK 09)
```powershell
.\.venv\Scripts\python.exe -m src.evaluation.run_advanced_analysis --stage all --resume
```

### Chạy Giải thích Mô hình SHAP, Permutation Importance & Business Insights (TASK 10)
```powershell
.\.venv\Scripts\python.exe -m src.evaluation.run_explainability --stage all --resume
```
> **Lưu ý chính sách đầu ra chính thức (`DEC-047`):** Backend `PredictionService` & `ExplanationService` xuất `probability_score`, `threshold` (`0.1547673640213468`) và `alert` nhị phân (`int(score >= threshold)`), không sử dụng cột `risk_band` 3 tầng trong sản phẩm chính thức.

### Chạy toàn bộ bộ kiểm thử pytest
```powershell
.\.venv\Scripts\python.exe -m pytest -v tests
```

## 6. Trạng thái dự án và Roadmap

### Đã hoàn thành
- `TASK PRE-00`: Khởi tạo thư mục và repository Public (`PASS — APPROVED`).
- `TASK 00`: Khởi tạo project, `.venv/`, cấu hình trung tâm YAML, tài liệu quản lý và kiểm thử nền tảng (`PASS — APPROVED`).
- `TASK 01`: Thu thập 9 bảng Olist từ Kaggle (`olistbr/brazilian-ecommerce`), kiểm kê SHA-256, xây dựng Data Card, Data Dictionary, ERD, kiểm toán chất lượng dữ liệu, đánh giá tính khả thi target/giao trễ/câu hỏi nghiệp vụ và lập kế hoạch tích hợp cho TASK 02 (`PASS — APPROVED`).
- `TASK 02`: Tích hợp 9 bảng về cấp `order_id` (`data/interim/clean_orders.parquet` & `.csv`, `99,441 × 126`), xử lý Geolocation/Products/Items/Payments/Reviews, tính giao trễ theo ngày lịch, kiểm soát rò rỉ (`feature_availability_registry.csv`), đối chiếu 28 câu hỏi nghiệp vụ (`business_question_coverage_v2.csv`) và kiểm thử tái lập 2 lần (`PASS — APPROVED`).
- `TASK 03`: Hoàn thiện `src/business_analysis/` & `src/eda/`, `Population Registry` (`15`) & `KPI Registry` (`30`), EDA mô tả/đơn/hai/đa biến, phân tích 26 tháng & Kitagawa động, địa lý (`W10`, `DEC-013`), sản phẩm/seller (`W11`, `W12`), trải nghiệm khách hàng, kiểm định `H01–H07` + Holm, thiên lệch & độ nhạy (`W14`), `Business Insight Registry` (`10` insight × `20` cột), chuẩn hóa `Q01–Q28` (`W09`), `Dashboard Analytics Contract`, `52` bảng & `20` biểu đồ `300 DPI`, tái lập `55/55` CSV SHA-256 và `pytest 55/55 passed` (`PASS — APPROVED`).
- `TASK 04`: Hoàn thiện đính chính `W15–W19` (Case study `2018-06`, loại suy diễn nhân quả, đối soát `756` đơn itemless, `hypothesis_registry` `13` `Test_ID`), chuẩn hóa `T1 = order_approved_at`, `target_low_review` (`94,472` đơn; `12,140` pos = `12.8504%`), `Feature Availability v2` (`126` cột), `Feature Set A` (`66`) & `Feature Set B` (`93` = `A + 16 Seller PIT + 11 Route PIT`), Truncation (`3` mốc) & Future Perturbation (`48,677` dòng) đạt `Max_Abs_Diff = 0.0`, hợp đồng `EXP-02` & Streamlit Inference, tái lập `47/47` tệp SHA-256 và `pytest 63/63 passed` (`PASS — APPROVED`).
- `TASK 05`: Hoàn thiện `W22–W30` (`No-item` tách khỏi `Single-seller`, kiểm toán snapshot 44 cột, mở rộng Truncation/Perturbation 27 features `Max_Abs_Diff = 0.0`, Training–Serving Parity `11/11 = 93/93 PARITY_PASS`, Peak RSS `psutil`), chia tập thời gian `T1` 70/15/15 (`66,130 / 14,171 / 14,171`, `0` chia đôi timestamp trùng), Label Availability Purging (`62,654` Eff Train / `11,560` Eff Val / `77,642` Refit Option B), Expanding 5-Fold CV, Preprocessing `PREPROCESSOR_ONLY` (`A: 563`, `B: 590`), khóa giao thức `EXP-PROP-02` (`ΔAP >= 0.005`), Test Lock, tái lập SHA-256 `65/65` + `4/4` joblib và `pytest 70/70 passed` (`PASS — APPROVED`).
- `TASK 06`: Khóa `DEC-029..033` & `W31–W35`, xây dựng Shared Evaluation Framework, huấn luyện `DummyClassifier(strategy="prior", random_state=42)` trên `Effective Train` (`62,654` đơn, prior = `0.135746`), đánh giá `Effective Validation` (`11,560` đơn, `AP = 0.108997`, `ROC-AUC = 0.5`, `Brier = 0.097832`), 5-fold Expanding CV (`Mean AP = 0.153781 ± 0.032458`), kiểm chứng toán học độc lập, reload parity (`W35`), 12 biểu đồ 300 DPI, `model_comparison_registry.csv`, tái lập `14/14` và `pytest 77/77 passed` (`PASS — APPROVED`).
- `TASK 07`: Hoàn thiện Preflight Gate (`W36–W42` Case A), Fold 3 CPU/RAM Benchmark (`Peak RSS 733.75 MB`), khóa `176` ứng viên (`16/24/24/24 × A/B`), huấn luyện `8` cặp `before-tuning` (`1,132s`), thực thi **`880/880` CV tuning fits** hỗ trợ atomic resume (`0` lỗi), huấn luyện `8` cấu hình tốt nhất theo Option A (`62,654`), đánh giá `Effective Validation` (`11,560` đơn; Top Provisional `Val AP`: `Random Forest A = 0.216009`, `Random Forest B = 0.207890`, `LightGBM A = 0.207837`, `LightGBM B = 0.203308`, `LogReg A = 0.200259`), `16/16` reload parity & smoke tests, `9` cụm biểu đồ `300 DPI`, đề xuất `EXP_02_PRE_TEST_LOCK_PROPOSAL.md`, tái lập tập con `12/12`, và `pytest 83/83 passed` (`PASS — APPROVED`).
- `TASK 08`: Hoàn thiện chuyển tiếp `W43–W49` (gồm bổ sung `fig05_groupC_confusion_matrices_setA.png`), lựa chọn và khóa bất biến **Main Model** (`random_forest_a_after_tuning`, `66` Base Features, Option A, `threshold=0.1547673640213468`, gói 14 tệp tại `models/main_model/`), huấn luyện/khóa Controlled Ablation `A/B1/B2/B3` trước Test (`controlled_ablation_lock.json`), niêm phong `PRE_TEST_LOCK_MANIFEST.sha256`, mở Test 2 pha có kiểm soát (`14,171` đơn), đánh giá `17` trạng thái + `B1/B2` (`Main Model Test AP = 0.171554` #1/17 vs Dummy `0.095830`; `ROC-AUC = 0.585716`; `Brier = 0.085264`; `Opt F1+ = 0.216435`), kiểm chứng toán học (`max_diff = 5.55e-17`), `PSI = 0.0203`, `12` biểu đồ `300 DPI`, kiểm thử `PredictionService` (`max_diff = 1.39e-17`), tái lập không refit `6/6` và `26` báo cáo TASK 08 (`PASS — APPROVED`).
- `TASK 09`: Hoàn thành `W50–W57` Preflight & Frozen Integrity (`replay max_diff = 1.11e-16`), Error & Segment Analysis (`TP=374, FP=1,724, FN=984, TN=11,089`; `120` lát cắt; Holm-Bonferroni), Threshold & Top-K Capacity (`1–30%`), Business Cost & Break-even (`4.6096 < Cost_FN/Cost_FP < 11.2693`), Temporal/Feature/Score/Calibration Drift (`Val→Test Score PSI = 0.0203`, giải trình dip `2018-07 AP = 0.1461`), **`EXP-PROP-02`** Controlled Ablation `A/B1/B2/B3` + `2,000`-rep Paired Day-Cluster Bootstrap (`B3 - A = -0.012163`, `95% CI [-0.018716, -0.005795]`, `H1` không được ủng hộ; giữ nguyên Main Model), Cold-start/Thin-history, Snapshot Sensitivity, Rolling vs Frozen History, What-if `T1` (`8` cases), `8` biểu đồ `300 DPI`, tái lập Bootstrap `seed=42` và `26` báo cáo TASK 09 (`PASS — APPROVED`).
- `TASK 10`: Hoàn tất commit & push Git Baseline `TASK 00–09` (`20bbe40`), hoàn thành `W58–W64` (niêm phong 26 báo cáo TASK 09, Holm secondary contrasts, chuẩn hóa phi nhân quả, replay `19/19` pipelines `<= 2.22e-16`, Binary Alert Policy `DEC-047`), benchmark TreeSHAP (`max_err <= 7.77e-16`), ánh xạ `563 -> 66 -> 8` (`5/5 PASS`), Global TreeSHAP (`Val n=1,000`, `Test n=1,000`, `max_err <= 1.50e-15`), AP Permutation Importance & RF Native comparison (`SHAP-Perm Val rho = 0.3164`; `SHAP-Native rho = 0.9260`), Local TreeSHAP (`20` cases TP/TN/FP/FN + error groups), Stability (`Val-Test rho = 0.9946`), What-If SHAP (`6` kịch bản, `5/6` lật alert, `reconciliation < 1e-15`), `ExplanationService` (`Warm Predict+Explain = 0.8306s`), Advanced Business Insights & Playbook, Dashboard Handoff, `8` biểu đồ `300 DPI` và `26` báo cáo TASK 10 (`PASS — APPROVED`).

### Chưa triển khai (Planned / Pending)
- `TASK 11`: Ứng dụng Streamlit 4 trang tiếng Việt (`Pending`).
- `TASK 12`: Kiểm thử toàn diện và tái lập (`Pending`).
- `TASK 13`: Báo cáo DOCX, Slide PPTX và Video demo (`Pending`).
- `TASK 14`: Kiểm toán và đóng gói nộp bài (`Pending`).

## 7. Giới hạn dữ liệu

- Dataset Olist không cung cấp cột nhãn hoàn trả vật lý trực tiếp; nghiên cứu sử dụng tín hiệu đánh giá thấp (`review_score <= 2`) làm biến đại diện cho trải nghiệm tiêu cực và không tuyên bố dự đoán hoàn trả thực tế.
- Đơn hàng không có đánh giá (`768` đơn) hoặc bị hủy (`625` đơn) cần được phân tách phân tích riêng.
- Cần phân biệt rạch ròi giữa phân tích mô tả sau giao hàng và bài toán dự báo sớm trước khi giao hàng hoàn tất để tránh rò rỉ thông tin tương lai (ví dụ: ngày giao hàng thực tế và độ trễ giao hàng thực tế).
