# ĐỀ XUẤT KHÓA GIAO THỨC EXP-PROP-02 TRƯỚC KHI MỞ TEST (TASK 08–09)

- **Nguồn chuẩn bị:** TASK 07 (`random_forest` đạt `Val_AP(B) = 0.207890` vs `Val_AP(A) = 0.216009`, `Delta_AP = -0.008118`).
- **Trạng thái:** `PROPOSED_FOR_TASK_08_PRE_TEST_LOCK` (chưa thực hiện Controlled Ablation B1/B2 hay Paired Bootstrap CI 95% trong TASK 07; chưa mở Test).
- **Kế hoạch khóa tại TASK 08 trước khi mở Test (`14,171` đơn):**
  1. Chọn họ mô hình chính từ xếp hạng Validation (`W32`) và **khóa cố định hyperparameters** từ bộ B hoặc một cấu hình chung được phê duyệt cho Controlled Ablation `A (66)` vs `B1 (82)` vs `B2 (77)` vs `B3 (93)`.
  2. Giữ nguyên `T1 = order_approved_at`, Rolling As-of History (`< T1`, `DEC-024`), cùng `Effective Train (62,654)` & `Effective Validation (11,560)`.
  3. Chạy Paired Bootstrap `2,000` replicates (`seed=42`, block `prediction_date`, percentile CI 95%) và phân tích theo 7 phân khúc lịch sử (`cold-start`, `thin 1–4`, `sufficient >=5`, `multi-seller`).
  4. Không tự sửa search space hay threshold dựa trên Test.
