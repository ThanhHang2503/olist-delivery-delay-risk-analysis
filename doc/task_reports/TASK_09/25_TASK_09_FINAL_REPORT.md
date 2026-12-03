# 25_TASK_09_FINAL_REPORT — BÁO CÁO TỔNG HỢP CUỐI TASK 09

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:30_

## 1. Mục tiêu & Quyết định đã duyệt
- Thực hiện toàn diện phân tích lỗi, phân khúc, độ nhạy ngưỡng/capacity/chi phí, drift, Controlled Ablation `A/B1/B2/B3`, Paired Day-Cluster Bootstrap `2,000` replicates (`EXP-PROP-02`), Cold-start/Thin-history, Snapshot/Rolling-vs-Frozen Sensitivity, What-if hợp lệ tại `T1` và bàn giao sẵn sàng cho `TASK 10`–`11`.
- Ghi nhận `DEC-042..DEC-045` & `W50–W57` trong `PROJECT_REQUIREMENTS_V2.0.md` và `DECISION_LOG.md`.

## 2. Kết quả cốt lõi đã kiểm chứng trên Nominal Test (`14,171` đơn)
- **Main Model bất biến (`DEC-042`):** `random_forest_a_after_tuning`, `SHA-256 = 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c`, threshold khóa `0.1547673640213468`, `Test AP = 0.171554` (`+0.075724` trên `Dummy = 0.095830`, Ratio `1.7902x`, Gain `+79.02%`), `TP=374, FP=1,724, FN=984, TN=11,089`.
- **EXP-PROP-02 Controlled Ablation & 2,000-Rep Paired Day-Cluster Bootstrap (`DEC-043`):**
  - `A = 0.171554`, `B1 = 0.165841`, `B2 = 0.159567`, `B3 = 0.159390`.
  - Primary contrast `Delta AP (B3 - A) = -0.012163`, `95% Percentile CI = [-0.018716, -0.005795]` (`2000/2000` valid replicates across `70` prediction days). Kết luận: **`NEGATIVE_DEGRADATION_IN_TEST_COHORT`** (không đạt ngưỡng thực tế `>= +0.005`; bảo toàn Feature Set A).
- **Business Cost Break-Even (`DEC-045`):** Lợi thế tuyến tính giả định của Main Model nằm trong khoảng **`4.6096 < Cost_FN / Cost_FP < 11.2693`**.
- **Sensitivity & Drift:** `Main Score PSI Val→Test = 0.020315`; Rolling vs Frozen History giữ nguyên tuyệt đối Variant A (`max_diff = 0.0`); What-if thay đổi hợp lệ trên `8` case qua structured payload đồng nhất.

## 3. Kiểm thử, Tài nguyên, Git & Sẵn sàng TASK 10
- **Pytest:** `92 passed, 0 failed, 0 skipped via pytest -v tests` | **Pip check:** `No broken requirements found.`
- **Git Audit:** `.git/HEAD = ref: refs/heads/main`, `.git/logs/HEAD = False` (không commit/push).
- **Quyết định chờ người dùng duyệt trước TASK 10–11:**
  1. Nghiệm thu chính thức `TASK 09` & kết luận `EXP-PROP-02` (`NEGATIVE_DEGRADATION_IN_TEST_COHORT`).
  2. Phê duyệt chính sách hiển thị 3 tầng `Risk Band` (`LOW / MEDIUM / HIGH`) hay giữ hiển thị cảnh báo nhị phân + score trên Dashboard `TASK 11` (`W53`).
  3. Ghi nhận yêu cầu cung cấp mẫu báo cáo Word trước `TASK 13`.

