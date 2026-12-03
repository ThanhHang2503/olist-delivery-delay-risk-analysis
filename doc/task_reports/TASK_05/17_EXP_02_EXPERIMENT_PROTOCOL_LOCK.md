# 17 — EXP-PROP-02 (`EXP-02-HISTORICAL-FEATURES`) PROTOCOL LOCK REPORT (TASK 05.21)

Xem văn bản giao thức đã khóa V2.0 tại [EXP_02_HISTORICAL_FEATURES_PROTOCOL.md](file:///D:/olist-delivery-delay-risk-analysis/doc/experiments/EXP_02_HISTORICAL_FEATURES_PROTOCOL.md), cấu hình [historical_experiment_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/historical_experiment_config.yaml), kiểm chứng công bằng tại [feature_set_fairness_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/feature_set_fairness_audit.csv) và sơ đồ [14_exp02_experimental_design.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/14_exp02_experimental_design.png).

## 1. Các tham số đã khóa chính thức theo `DEC-024..DEC-028`

- **Câu hỏi nghiên cứu:** Liệu việc bổ sung `27` đặc trưng lịch sử Point-in-Time (`16 Seller + 11 Route`, toán tử `< T1`) có cải thiện khả năng phát hiện tín hiệu đánh giá thấp so với chỉ dùng `66` đặc trưng cơ sở tại `T1` (`Feature Set A`) hay không?
- **Giả thuyết thống kê & Ngưỡng ý nghĩa thực tế (`DEC-025`):**
  - $\Delta\text{AP} = \text{AP}(B_3) - \text{AP}(A)$ với $H_0: \Delta\text{AP} \le 0$ vs $H_1: \Delta\text{AP} > 0$.
  - Ngưỡng ý nghĩa thực tế khóa trước: **`ΔAP >= 0.005`** (phân biệt rõ với p-value/Bootstrap CI).
  - Metric hỗ trợ: `Recall+`, `F1+`, `ROC-AUC`, `Brier Score`.
- **Giao thức Paired Bootstrap (`DEC-028`):** `2,000` replicates, `95% Percentile CI`, `random_seed = 42`, resampling theo **block ngày dự đoán (`prediction_date`)** để kiểm soát tương quan thời gian; ghi log nếu gặp replicate đơn lớp.
- **Tách bạch hai chế độ thực nghiệm ở TASK 09:**
  - *(A) Controlled Ablation:* Giữ nguyên hyperparameters để cô lập tác động thuần của `A (66)` vs `B1 (82)` vs `B2 (77)` vs `B3 (93)`.
  - *(B) Optimized Feature-set Comparison:* Mỗi tập đặc trưng tuning cùng ngân sách search & 5 expanding folds.
- **Phân khúc lịch sử bắt buộc (`DEC-026`):** `Cold-start (0)`, `Thin history (1–4)`, `Sufficient history (>=5)` cho cả Seller và Route + `Multi-seller`; giữ nguyên toàn bộ đơn cold-start ở cả A và B.
- **Vai trò sinh viên:** Người dùng đã phê duyệt hướng nghiên cứu, metric, ngưỡng `0.005`, paired bootstrap, ablation `A/B1/B2/B3` và phân khúc `1–4`; chưa chạy huấn luyện và chờ sinh viên kiểm chứng kết quả thực nghiệm tại TASK 09.
