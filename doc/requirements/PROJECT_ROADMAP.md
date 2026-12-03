# LỘ TRÌNH THỰC HIỆN DỰ ÁN (PROJECT ROADMAP — 15 TASKS)

Dự án được tổ chức thành 15 task tuần tự từ `TASK 00` đến `TASK 14`. Không tự động triển khai task tiếp theo khi task hiện tại chưa được nghiệm thu và phê duyệt bởi người dùng.

---

## TASK 00 — Khởi tạo project và môi trường
- **Mục tiêu:** Kiểm tra hiện trạng thư mục/Git, khảo sát cấu hình máy, thiết lập `.venv/`, cài đặt thư viện chuẩn, tạo cấu trúc thư mục, thiết lập file cấu hình trung tâm và bộ tài liệu quản lý/yêu cầu.
- **Phạm vi:** Hạ tầng kỹ thuật local, môi trường Python, cấu hình YAML, tài liệu đặc tả/lộ trình/nhật ký, entry point `main.py` tối thiểu và kiểm thử nền tảng. Không tải dữ liệu, không EDA, không huấn luyện mô hình.
- **Phụ thuộc:** TASK PRE-00 (tạo thư mục dự án và khởi tạo Git).
- **Sản phẩm đầu ra:** `.venv/`, `requirements.txt`, cấu trúc thư mục chuẩn, `configs/*.yaml`, `doc/requirements/*`, `doc/logs/*`, `README.md`, `.gitignore`, `main.py`, `tests/*`, báo cáo tại `doc/task_reports/TASK_00/`.
- **Acceptance Criteria:** Môi trường `.venv` hoạt động, `pip check` sạch, import thư viện thành công, config hợp lệ, `main.py` và `pytest` chạy đạt, không tạo dữ liệu/metrics giả, không commit/push.
- **Điều kiện chuyển task:** Người dùng phê duyệt báo cáo `TASK 00`.

## TASK 01 — Thu thập và kiểm tra dataset
- **Mục tiêu:** Đưa toàn bộ các bảng dữ liệu Olist vào `data/raw_data/`, kiểm tra tính toàn vẹn, kích thước, lược đồ cột, khóa liên kết và lập Data Card / Data Dictionary ban đầu.
- **Phạm vi:** Thu thập, kiểm kê và đánh giá chất lượng thô của từng bảng Olist. Chưa gộp bảng và chưa làm sạch.
- **Phụ thuộc:** `TASK 00`.
- **Sản phẩm đầu ra:** Bộ CSV Olist trong `data/raw_data/`, metadata schema, Data Card nháp, báo cáo `TASK 01`.
- **Acceptance Criteria:** Xác minh đủ các bảng cần thiết, không chỉnh sửa dữ liệu gốc, thống kê chính xác số dòng/cột/kiểu dữ liệu/missing/khóa chính.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 01`.

## TASK 02 — Tích hợp và làm sạch dữ liệu
- **Mục tiêu:** Tích hợp các bảng Olist về đúng đơn vị quan sát `order_id`, xử lý kiểu dữ liệu thời gian, kiểm tra trùng lặp, giá trị thiếu, ngoại lai, đơn hủy và đơn không có đánh giá.
- **Phạm vi:** Làm sạch, chuẩn hóa và tích hợp bảng thành tập dữ liệu cấp đơn hàng lưu tại `data/interim/`. Chưa tạo đặc trưng mô hình hóa.
- **Phụ thuộc:** `TASK 01`.
- **Sản phẩm đầu ra:** Module `src/data_ingestion/` và `src/preprocessing/`, dữ liệu tích hợp cấp `order_id`, cập nhật Data Dictionary, kiểm thử toàn vẹn dữ liệu, báo cáo `TASK 02`.
- **Acceptance Criteria:** Không trùng `order_id`, bảo toàn quy mô mẫu hợp lý, phân tách minh bạch đơn thiếu review và đơn hủy.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 02`.

## TASK 03 — EDA và phân tích nghiệp vụ ban đầu
- **Mục tiêu:** Khám phá phân phối dữ liệu, xu hướng theo thời gian, biến động theo khu vực, sản phẩm, người bán, thời gian xử lý/vận chuyển, độ trễ giao hàng và tỷ lệ đánh giá thấp.
- **Phạm vi:** Phân tích thống kê mô tả, trực quan hóa và kiểm định giả thuyết ban đầu dựa trên dữ liệu thật.
- **Phụ thuộc:** `TASK 02`.
- **Sản phẩm đầu ra:** Module `src/eda/`, notebook EDA, biểu đồ tại `artifacts/figures/`, bảng thống kê tại `artifacts/tables/`, báo cáo `TASK 03`.
- **Acceptance Criteria:** Mọi nhận định có số liệu, kích thước mẫu và giai đoạn tham chiếu; không suy diễn nhân quả thiếu căn cứ.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 03`.

## TASK 04 — Feature Engineering và xác định Target
- **Mục tiêu:** Chốt định nghĩa Target (`review_score <= 2`), phân tách rõ khung phân tích sau giao hàng và bài toán dự báo sớm trước khi giao hàng hoàn tất, xác định thời điểm dự báo (cutoff) và bộ đặc trưng hợp lệ chống Data Leakage.
- **Phạm vi:** Xây dựng đặc trưng trong `src/feature_engineering/`, kiểm tra rò rỉ dữ liệu, lưu tập dữ liệu phân tích tại `data/processed/`.
- **Phụ thuộc:** `TASK 03`.
- **Sản phẩm đầu ra:** Module `src/feature_engineering/`, tập dữ liệu xử lý trong `data/processed/`, tài liệu mô tả đặc trưng và kiểm soát leakage, báo cáo `TASK 04`.
- **Acceptance Criteria:** Không chứa đặc trưng tương lai trong tập dự báo sớm; kiểm thử tự động xác nhận không rò rỉ thông tin hậu nghiệm.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 04`.

## TASK 05 — Thiết lập thực nghiệm
- **Mục tiêu:** Hiện thực hóa chia tập dữ liệu theo thời gian (`70/15/15` trên `order_purchase_timestamp`, `shuffle=False`), thiết lập pipeline tiền xử lý fit trên tập Train và cấu hình `time-aware cross-validation`.
- **Phạm vi:** Chia dữ liệu, xây dựng preprocessing pipeline chống rò rỉ (`ColumnTransformer`), xác nhận phân phối các tập Train/Validation/Test.
- **Phụ thuộc:** `TASK 04`.
- **Sản phẩm đầu ra:** Dữ liệu/chỉ số chia tập, preprocessing pipeline lưu sạch, kiểm thử không rò rỉ giữa Train và Validation/Test, báo cáo `TASK 05`.
- **Acceptance Criteria:** Tổng tỷ lệ bằng `1.0`, thứ tự thời gian nghiêm ngặt (`max(Train) <= min(Val)`, `max(Val) <= min(Test)`), Test hoàn toàn cách ly.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 05`.

## TASK 06 — Xây dựng Baseline
- **Mục tiêu:** Huấn luyện và đánh giá mô hình Baseline (`Dummy Classifier`) trên tập Train/Validation làm mốc tham chiếu công bằng cho các mô hình tiếp theo.
- **Phạm vi:** Chạy Baseline, ghi nhận đầy đủ bộ chỉ số ưu tiên và bổ sung, thời gian huấn luyện/suy luận.
- **Phụ thuộc:** `TASK 05`.
- **Sản phẩm đầu ra:** Artifact Baseline tại `models/baseline/`, bảng metrics tại `artifacts/metrics/`, báo cáo `TASK 06`.
- **Acceptance Criteria:** Có mốc tham chiếu thực nghiệm tái lập được với `seed=42`, chưa dùng tập Test để chọn hay tuning.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 06`.

## TASK 07 — Huấn luyện và tuning 4 mô hình
- **Mục tiêu:** Huấn luyện và tinh chỉnh siêu tham số cho 4 mô hình ứng viên: `Logistic Regression`, `Decision Tree`, `Random Forest`, `LightGBM` bằng `time-aware CV` trên dữ liệu hợp lệ (không dùng Test).
- **Phạm vi:** Huấn luyện, theo dõi kết quả CV và tuning, lưu log thời gian chạy và mô hình ứng viên.
- **Phụ thuộc:** `TASK 06`.
- **Sản phẩm đầu ra:** Mô hình tại `models/trained/`, log tuning tại `artifacts/tuning/`, metrics trên Train/CV/Validation, báo cáo `TASK 07`.
- **Acceptance Criteria:** So sánh công bằng trên cùng tập dữ liệu và metrics; Test chưa bị chạm vào để tuning.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 07`.

## TASK 08 — Đánh giá và lựa chọn mô hình chính
- **Mục tiêu:** Đánh giá tổng hợp Baseline và 4 mô hình trên Validation (và kiểm chứng cuối cùng trên Test sau khi chốt), phân tích đánh đổi giữa hiệu suất (`PR-AUC`, `Recall`, `F1`), hiệu chuẩn (`Calibration`/`Brier Score`), thời gian, độ phức tạp và khả năng giải thích để lựa chọn **một mô hình chính**.
- **Phạm vi:** Đánh giá, phân tích ngưỡng tối ưu (threshold analysis trên Validation), kiểm tra overfitting/underfitting, lưu mô hình chính vào `models/main_model/`.
- **Phụ thuộc:** `TASK 07`.
- **Sản phẩm đầu ra:** Bảng so sánh mô hình, biểu đồ ROC/PR/Calibration/Learning/Validation Curves, mô hình chính tại `models/main_model/`, báo cáo `TASK 08`.
- **Acceptance Criteria:** Lựa chọn mô hình chính có căn cứ định lượng rõ ràng, ngưỡng quyết định có cơ sở trên Validation trước khi đánh giá trên Test.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 08`.

## TASK 09 — Phân tích lỗi, độ nhạy và Ablation
- **Mục tiêu:** Thực hiện Error Analysis (nhóm mẫu dự đoán sai FN/FP), Sensitivity Analysis, Ablation Study, What-if Analysis và thí nghiệm do sinh viên tự thiết kế.
- **Phạm vi:** Kiểm tra độ ổn định và giới hạn của mô hình chính trên các phân khúc dữ liệu thật.
- **Phụ thuộc:** `TASK 08`.
- **Sản phẩm đầu ra:** Kết quả tại `artifacts/error_analysis/` và `artifacts/sensitivity/`, module `src/evaluation/`, báo cáo `TASK 09`.
- **Acceptance Criteria:** Xác định rõ nhóm rủi ro dự đoán sai, lượng hóa tác động của các nhóm đặc trưng qua Ablation và ghi nhận đầy đủ thí nghiệm tự thiết kế.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 09`.

## TASK 10 — Explainability và phân tích nghiệp vụ chuyên sâu
- **Mục tiêu:** Giải thích toàn cục và cục bộ cho mô hình chính (SHAP/feature attribution phù hợp), kết hợp phân tích biến động theo thời gian/khu vực/người bán/ngành hàng để rút ra Business Insights chuẩn mực.
- **Phạm vi:** Tạo dữ liệu giải thích (`artifacts/explainability/`), bảng insight (`artifacts/business_insights/`), module `src/explainability/` và `src/business_analysis/`.
- **Phụ thuộc:** `TASK 09`.
- **Sản phẩm đầu ra:** Global/Local SHAP artifacts, báo cáo phân tích đóng góp & đề xuất hành động, báo cáo `TASK 10`.
- **Acceptance Criteria:** Mọi insight có số liệu, mẫu, nhóm tham chiếu, mức thay đổi, giới hạn; không đánh đồng SHAP với quan hệ nhân quả.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 10`.

## TASK 11 — Xây dựng Streamlit 4 trang
- **Mục tiêu:** Phát triển ứng dụng Streamlit tiếng Việt gồm đúng 4 trang: Tổng quan, So sánh mô hình, Dashboard 7 tab, và Ứng dụng thực tế (dự đoán đơn lẻ & hàng loạt CSV).
- **Phạm vi:** Xây dựng mã nguồn trong `app/` và `src/inference/`, kiểm tra tương tác Dynamic Filters, Drill-down, Period-over-Period, Contribution, Segment Analysis và xuất CSV.
- **Phụ thuộc:** `TASK 10`.
- **Sản phẩm đầu ra:** Mã nguồn `app/`, module `src/inference/`, ảnh chụp hoặc bằng chứng kiểm thử giao diện, báo cáo `TASK 11`.
- **Acceptance Criteria:** Đủ 4 trang và 7 tab hoạt động trên dữ liệu/artifact thật, không hard-code kết quả, không dùng LLM/chatbot.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 11`.

## TASK 12 — Kiểm thử và tái lập
- **Mục tiêu:** Mở rộng bộ kiểm thử `pytest` (unit, integration, schema, leakage, inference), chạy kiểm tra tái lập end-to-end với `seed=42` và kiểm tra tài liệu `requirements.txt` / môi trường.
- **Phạm vi:** Toàn bộ pipeline từ tiền xử lý đến suy luận và ứng dụng.
- **Phụ thuộc:** `TASK 11`.
- **Sản phẩm đầu ra:** Bộ test đầy đủ trong `tests/`, kết quả tái lập, báo cáo `TASK 12`.
- **Acceptance Criteria:** 100% test đạt, kết quả tái lập khớp với cấu hình và dữ liệu thực tế.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 12`.

## TASK 13 — Hoàn thiện báo cáo, slide và video
- **Mục tiêu:** Biên soạn báo cáo đồ án DOCX theo 12 mục chuẩn và trích dẫn APA 7th, thiết kế slide thuyết trình PPTX, chuẩn bị kịch bản/quay video demo và hoàn thiện AI Use Log / Contribution Log.
- **Điều kiện mẫu báo cáo bắt buộc:** Không tự chốt format báo cáo Word cuối kỳ; khi đến TASK 13 **phải nhắc người dùng gửi mẫu báo cáo** và giữ nguyên cấu trúc/format của mẫu, chỉ thay nội dung bằng đề tài Olist và kết quả thực nghiệm đã nghiệm thu.
- **Phạm vi:** Tổng hợp kết quả đã kiểm chứng từ các task trước vào sản phẩm học thuật.
- **Phụ thuộc:** `TASK 12`.
- **Sản phẩm đầu ra:** Báo cáo DOCX, Slide PPTX, Video demo, tài liệu tham khảo APA 7th, báo cáo `TASK 13`.
- **Acceptance Criteria:** Số liệu trong báo cáo/slide khớp 100% với artifacts; không sao chép nguyên văn nội dung AI; đủ 2 log theo quy định.
- **Điều kiện chuyển task:** Người dùng phê duyệt `TASK 13`.

## TASK 14 — Kiểm toán và đóng gói nộp bài
- **Mục tiêu:** Kiểm toán chéo toàn bộ Ma trận truy vết yêu cầu (`REQUIREMENTS_TRACEABILITY_MATRIX.csv`), kiểm tra sạch sẽ mã nguồn/thư mục và đóng gói đủ sản phẩm nộp bài vào `submission/3123410100BUITHITHANHHANG/`.
- **Phạm vi:** Kiểm toán cuối cùng và đóng gói bàn giao.
- **Phụ thuộc:** `TASK 13`.
- **Sản phẩm đầu ra:** Thư mục `3123410100BUITHITHANHHANG` hoàn chỉnh, báo cáo kiểm toán cuối cùng `TASK 14`.
- **Acceptance Criteria:** Đủ 5 sản phẩm bắt buộc và các sản phẩm bổ sung, toàn bộ yêu cầu đạt kiểm chứng.
- **Điều kiện chuyển task:** Kết thúc dự án sau khi người dùng xác nhận nghiệm thu.
