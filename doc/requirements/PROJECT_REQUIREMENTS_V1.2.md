# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V1.2

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (cập nhật Visibility sang `Public` tại TASK 01.0)**.

---

## A. Thông tin đề tài

- **Tên đề tài (Tiếng Việt):** PHÂN TÍCH ẢNH HƯỞNG CỦA ĐỘ TRỄ GIAO HÀNG ĐẾN RỦI RO HOÀN TRẢ ĐƠN HÀNG TRONG THƯƠNG MẠI ĐIỆN TỬ.
- **Tên đề tài (Tiếng Anh):** Delivery Delay & Return Risk Analysis.
- **Sinh viên thực hiện:** Bùi Thị Thanh Hằng.
- **MSSV:** 3123410100.
- **Lớp:** DCT1232.
- **Thư mục gốc dự án:** `D:\olist-delivery-delay-risk-analysis`.
- **Repository:** `olist-delivery-delay-risk-analysis` (Public, nhánh chính `main`).
- **Dataset:** Brazilian E-Commerce Public Dataset by Olist.
- **Ngôn ngữ lập trình chính:** Python.
- **Giao diện ứng dụng:** Streamlit (Tiếng Việt, 4 trang chính).
- **Mục tiêu:** Phân tích mối liên hệ và tác động của độ trễ giao hàng cùng các yếu tố vận chuyển, sản phẩm, người bán, khu vực và thời gian đến rủi ro trải nghiệm tiêu cực của khách hàng (đại diện qua điểm đánh giá thấp), từ đó xây dựng quy trình học máy dự báo sớm/đánh giá rủi ro có giải thích được và ứng dụng Streamlit hỗ trợ ra quyết định vận hành.
- **Phạm vi nghiên cứu:** Xây dựng dự án mới từ đầu bằng Python và Streamlit trên tập dữ liệu Olist, tuân thủ kiểm soát rò rỉ dữ liệu (Data Leakage), đảm bảo khả năng tái lập; không sử dụng dịch vụ trả phí, không dùng Power BI, không xây dựng hệ thống Frontend/Backend/Database tách rời, không bắt buộc triển khai trực tuyến.

---

## B. Quy trình 12 bước của giảng viên

1. Xác định bài toán.
2. Thu thập và hiểu dữ liệu.
3. Khám phá dữ liệu (EDA).
4. Tiền xử lý dữ liệu.
5. Thiết lập thực nghiệm.
6. Xây dựng nhiều phương pháp.
7. Đánh giá và so sánh.
8. Phân tích lỗi và độ nhạy.
9. Giải thích và thảo luận.
10. Phát triển ứng dụng.
11. Báo cáo đồ án.
12. Thuyết trình và vấn đáp.

---

## C. Yêu cầu dữ liệu

- Sử dụng **Brazilian E-Commerce Public Dataset by Olist**.
- Tích hợp các bảng dữ liệu phù hợp trong hệ sinh thái Olist.
- Tổng hợp dữ liệu ở đơn vị quan sát cấp **`order_id`**.
- Có tài liệu **Data Card** và **Data Dictionary** đầy đủ.
- Kiểm tra và xử lý minh bạch: giá trị thiếu (missing values), trùng lặp (duplicate), giá trị ngoại lai (outliers).
- Phân tích dữ liệu theo **thời gian** và **khu vực địa lý**.
- Phân tích chi tiết các khía cạnh: **sản phẩm**, **người bán**, **vận chuyển** và **trải nghiệm khách hàng**.
- Dữ liệu gốc lưu tại `data/raw_data/`, dữ liệu trung gian tại `data/interim/`, dữ liệu đã xử lý tại `data/processed/`, siêu dữ liệu tại `data/metadata/`.

---

## D. Yêu cầu khoa học

### D.1. Định nghĩa Target và ranh giới nghiên cứu
- **Target đại diện:** Tín hiệu trải nghiệm tiêu cực của khách hàng.
  - Lớp dương (Positive class, `1`): `review_score <= 2`.
  - Lớp âm (Negative class, `0`): `review_score > 2`.
- Đơn hàng không có đánh giá (`review_score` bị thiếu): **xử lý riêng**, không tự ý điền nhãn.
- Đơn hàng bị hủy (`canceled`): **phân tích riêng**.
- **Không tuyên bố** dự đoán hoàn trả thực tế và **không tự gán nhãn hoàn trả thực tế** khi bộ dữ liệu không cung cấp nhãn hoàn trả trực tiếp.

### D.2. Thiết lập thực nghiệm và kiểm soát rò rỉ dữ liệu (Data Leakage)
- Chia dữ liệu theo thời gian (**Temporal Split**) dựa trên cột `order_purchase_timestamp` với tỷ lệ **70% Train / 15% Validation / 15% Test**, không xáo trộn (`shuffle: false`), cố định hạt giống ngẫu nhiên `random_seed = 42`.
- Sử dụng chiến lược kiểm định chéo nhận thức thời gian (**time-aware cross-validation**).
- Tuyệt đối **không sử dụng tập Test** cho việc tinh chỉnh siêu tham số (tuning) hoặc lựa chọn mô hình.
- Kiểm soát nghiêm ngặt Data Leakage: không sử dụng đặc trưng tương lai.
- **Phân biệt rõ hai ngữ cảnh phân tích:**
  1. **Phân tích mô tả và liên hệ sau giao hàng** (Post-delivery descriptive & associative analysis).
  2. **Dự báo sớm trước khi giao hàng hoàn tất** (Early prediction before delivery completion).
- Ngày giao hàng thực tế và số ngày giao trễ thực tế **chỉ được sử dụng khi phù hợp với thời điểm phân tích**. Không được đưa vào mô hình dự báo sớm nếu tại thời điểm dự đoán chưa thể biết các giá trị này.
- Thời điểm dự báo cụ thể (prediction cutoff) và bộ đặc trưng hợp lệ sẽ được xác định chính thức tại **TASK 04**.

### D.3. So sánh, phân tích chuyên sâu và tái lập
- So sánh công bằng tất cả mô hình trên cùng thiết lập và bộ chỉ số ưu tiên (`PR-AUC`, `Recall` lớp dương, `F1-score` lớp dương) cùng các chỉ số bổ sung (`Accuracy`, `Precision`, `Macro-F1`, `ROC-AUC`, `Brier Score`, `Training Time`, `Inference Time`).
- Thực hiện tuning phù hợp trên tập huấn luyện/validation.
- Lựa chọn **một mô hình chính** dựa trên bằng chứng thực nghiệm (không chọn trước).
- Thực hiện đầy đủ: **Error Analysis**, **Sensitivity Analysis**, **Ablation Study**, **What-if Analysis**.
- Thực hiện **Explainability** (giải thích toàn cục và cục bộ).
- Có ít nhất **một thí nghiệm do sinh viên tự thiết kế**.
- Đảm bảo khả năng tái lập hoàn toàn (**Reproducibility**).

---

## E. Yêu cầu mô hình

Triển khai và so sánh đúng danh sách 5 phương pháp:
1. **Dummy Classifier** (Baseline).
2. **Logistic Regression**.
3. **Decision Tree**.
4. **Random Forest**.
5. **LightGBM**.

Không lựa chọn trước mô hình chính, không thiết lập trước hyperparameters tối ưu hay threshold tối ưu trước khi thực nghiệm.

---

## F. Yêu cầu ứng dụng Streamlit

Ứng dụng xây dựng bằng **Streamlit** (ngôn ngữ tiếng Việt), gồm **đúng 4 trang chính**:

### Trang 01 — Tổng quan
- Giới thiệu đề tài, mục tiêu, câu hỏi nghiên cứu.
- Mô tả dataset và KPI tổng quan.
- Pipeline phân tích, danh sách mô hình và giới hạn nghiên cứu.

### Trang 02 — So sánh mô hình
- So sánh Baseline và toàn bộ 4 mô hình ứng viên.
- Trình bày các metrics, kết quả Cross-validation, Tuning.
- Thời gian chạy, độ phức tạp, ưu/nhược điểm, khả năng giải thích.
- Căn cứ khoa học lựa chọn mô hình chính.

### Trang 03 — Dashboard phân tích và đánh giá mô hình chính (Trọng tâm)
Gồm **7 tab nội bộ**:
1. Đánh giá hiệu suất mô hình.
2. Phân tích theo thời gian.
3. Phân tích theo khu vực.
4. Phân tích yếu tố ảnh hưởng và biến động.
5. Phân tích lỗi và độ nhạy.
6. Giải thích mô hình.
7. Insight và đề xuất hành động.

**Các phương pháp đánh giá bắt buộc (khi có ý nghĩa với mô hình và dữ liệu thực tế):**
- Accuracy, Precision, Recall, F1.
- ROC Curve, PR Curve, Confusion Matrix, Classification Report.
- Cross-validation Mean và Std; Training/Validation/Test Performance.
- Learning Curve, Validation Curve, Calibration Curve, Brier Score.
- Threshold Analysis, đánh giá Overfitting và Underfitting.
- Training Time và Inference Time.
- Error Analysis, Sensitivity Analysis, Ablation Study, What-if Analysis.
- Global và Local Explainability.

**Yêu cầu phân tích nghiệp vụ trên Dashboard:**
- Hỗ trợ trả lời các câu hỏi trọng tâm: tháng có tỷ lệ giao trễ cao nhất/thấp nhất và nguyên nhân; nhóm sản phẩm và khu vực đóng góp vào biến động; người bán có tỷ lệ giao trễ cao; biến động số lượng đơn hàng, thời gian xử lý và vận chuyển; liên hệ giữa độ trễ giao hàng và tỷ lệ đánh giá thấp; liên hệ của khoảng cách, phí vận chuyển, khối lượng, kích thước sản phẩm với độ trễ; nhóm đơn hàng mô hình thường dự đoán sai; lý do đơn hàng bị đánh giá rủi ro cao; vấn đề doanh nghiệp nên ưu tiên xử lý.
- **Chuẩn mực mỗi nhận định:** phải có số liệu minh chứng, số lượng mẫu, nhóm/giai đoạn tham chiếu, mức thay đổi, phân tích nhóm đóng góp, biểu đồ/bảng, giới hạn nhận định, ý nghĩa nghiệp vụ và đề xuất hành động nếu đủ căn cứ.
- **Tính năng tương tác:** Dynamic Filters, Drill-down, Period-over-Period Comparison, Contribution Analysis, Segment Analysis.
- **Ràng buộc khoa học:** không tự suy diễn nguyên nhân khi thiếu bằng chứng; không đánh đồng tương quan, Feature Importance hoặc SHAP với quan hệ nhân quả; không tích hợp chatbot hoặc API LLM để sinh insight (ưu tiên logic thống kê trên dữ liệu thật).

### Trang 04 — Ứng dụng thực tế
- Chỉ sử dụng **một mô hình chính** đã chọn và **preprocessing pipeline** đã huấn luyện.
- Hỗ trợ nhập thông tin đơn hàng (dự đoán đơn lẻ) và tải tệp CSV (dự đoán hàng loạt).
- Kiểm tra hợp lệ dữ liệu đầu vào.
- Hiển thị xác suất/điểm rủi ro phù hợp, giải thích dự đoán, phân nhóm rủi ro theo threshold có căn cứ và đề xuất hành động.
- Hiển thị danh sách đơn hàng có tín hiệu rủi ro và cho phép xuất kết quả CSV.
- Không dùng Power BI, không xây dựng hệ thống Frontend/Backend riêng.

---

## G. Sản phẩm nộp bài

Thư mục nộp bài: `3123410100BUITHITHANHHANG`.

### 5 sản phẩm bắt buộc:
- **a/** Báo cáo đồ án (`DOCX`).
- **b/** Slide thuyết trình (`PPTX`).
- **c/** Dữ liệu dùng phân tích.
- **d/** Source code chương trình phân tích (`PY`).
- **e/** Video demo.

### Sản phẩm bổ sung:
- Source code ứng dụng Streamlit, mô hình chính, preprocessing pipeline.
- Data Card, Data Dictionary, Metrics CSV, biểu đồ PNG, kết quả thực nghiệm, kết quả phân tích lỗi và độ nhạy, kết quả giải thích mô hình, Business Insights.
- `README.md`, `requirements.txt`, `AI_USE_LOG.csv`, `CONTRIBUTION_LOG.csv`.

---

## H. Cấu trúc báo cáo

1. Trang bìa, tóm tắt.
2. Giới thiệu.
3. Dữ liệu.
4. EDA.
5. Tiền xử lý.
6. Phương pháp và thiết lập thực nghiệm.
7. Kết quả và so sánh.
8. Phân tích lỗi và thảo luận.
9. Ứng dụng Streamlit.
10. Kết luận và hướng phát triển.
11. Tài liệu tham khảo chuẩn APA 7th.
12. Phụ lục.

---

## I. Thang điểm

| Thành phần đánh giá | Tỷ trọng |
|---|---:|
| Bài toán và câu hỏi nghiên cứu | 10% |
| Dữ liệu, EDA và preprocessing | 15% |
| Baseline và đa phương pháp | 20% |
| Thiết kế thực nghiệm và tuning | 15% |
| Đánh giá, so sánh và error analysis | 15% |
| Diễn giải và kết luận | 10% |
| Reproducibility | 5% |
| Báo cáo | 5% |
| Thuyết trình và vấn đáp cá nhân | 5% |
| **Tổng** | **100%** |

---

## J. Quy định sử dụng AI

- Tuyệt đối không tạo dữ liệu giả hoặc kết quả thực nghiệm giả.
- Không sao chép nguyên văn nội dung do AI tạo vào báo cáo đồ án.
- Duy trì đầy đủ **AI Use Log** (`doc/logs/AI_USE_LOG.csv`) và **Contribution Log** (`doc/logs/CONTRIBUTION_LOG.csv`).
- Có ít nhất **một thí nghiệm do sinh viên tự thiết kế**.
- Sinh viên chịu trách nhiệm kiểm chứng toàn bộ mã nguồn, số liệu và kết quả thực nghiệm.
- Chuẩn bị khả năng trả lời hai câu hỏi cá nhân khi bảo vệ đồ án.
