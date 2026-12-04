# 25_TASK_10_FINAL_REPORT — BÁO CÁO TỔNG HỢP CUỐI TASK 10

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## 1. Mục tiêu, Nghiệm thu TASK 09 & Git Baseline (`DEC-046..049`)
- Ghi nhận `TASK 09 = PASS / APPROVED`; ban hành [PROJECT_REQUIREMENTS_V2.1.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V2.1.md).
- Hoàn tất Git Baseline (`20bbe40bbd67dabefb37c7a9a393d0a85d71f0c4`) trên `origin/main` trước mã nguồn TASK 10; không tự commit/push TASK 10.
- Hoàn tất `W58–W64`: manifest 26 báo cáo TASK 09, Holm-Bonferroni phụ `EXP-PROP-02`, sửa diễn đạt phi nhân quả `W60`, replay `19/19` pipelines (`max_diff = 2.22e-16`), áp dụng chính thức **Binary Alert Policy (`DEC-047`)** loại bỏ `risk_band` 3 tầng khỏi output chính thức.

## 2. Main Model Integrity & Kết quả Explainability cốt lõi
- **Main Model bất biến:** `random_forest_a_after_tuning`, `SHA-256 = 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c`, `threshold = 0.1547673640213468`, `Test AP = 0.171554`.
- **TreeSHAP (`tree_path_dependent`, Class-1 Probability Space):** Additivity `max_err = 1.50e-15` (`0` failed), conserved `563 -> 66 -> 8` (`< 1e-12`).
- **Top #1 Global Raw SHAP (Val `n=1,000`):** `purchase_month_cos` (`Mean |SHAP| = 0.008378`).
- **Top #1 Permutation AP (Val `n=11,560`, 5 repeats):** `n_items` (`Mean ΔAP = 0.011001`).
- **Đối chiếu 3 phương pháp (Val):** `Spearman ρ(SHAP, Perm) = 0.3164`, `Top-10 Overlap = 5/10`.
- **Local SHAP (`20` cases) & What-If SHAP (`6` scenarios):** `0` failed additivity, ΔScore khớp ΣΔSHAP `< 1e-6`; hoàn thiện `Business Insights`, `Operational Playbook`, `ExplanationService` & `Dashboard Handoff` (`4` trang / `7` tab) cho TASK 11.

## 3. Kiểm thử, Tài nguyên, Git Audit & Chờ duyệt
- **Runtime tổng:** `47.68s` | **Peak RSS:** `564.07 MB`.
- **Pytest:** `97 passed in 168.78s (tests/test_project_foundation.py .. tests/test_task10_explainability.py; 0 failed, 0 skipped)` | **Pip check:** `No broken requirements found.`.
- **Quyết định chờ duyệt trước TASK 11:** Nghiệm thu `PASS TASK 10`, phê duyệt giao diện Streamlit 4 trang/7 tab theo `DEC-047` Binary Alert Policy, và giữ nguyên lưu ý nhắc mẫu DOCX ở `TASK 13`.

