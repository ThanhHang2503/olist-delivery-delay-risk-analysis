# 25 — BÁO CÁO TỔNG KẾT TASK 07: HUẤN LUYỆN, TUNING & SO SÁNH ỨNG VIÊN

- **Trạng thái:** `PASS — WAITING_FOR_USER_APPROVAL` (`selected_main_model = null`, `selected_threshold = null`, `Test = LOCKED`, `TASK 08–14 = PENDING`).
- **Preflight Gate (`W36–W42`):** `7/7 PASS` (xác nhận `W36` Trường hợp A với `0` bản ghi `== cutoff`).
- **Hardware & Tuning (`DEC-035`):** CPU `4` nhân / `8` luồng (`23.69 GB` RAM), hoàn thành **`880/880` CV fits (`176/176` cấu hình)** không lỗi (`failed=0, retry=0`) nhờ cơ chế atomic resume.
- **Hiệu suất nổi bật trên Effective Validation (`11,560` đơn):** Ứng viên tạm thời đứng hạng 1 theo tiêu chuẩn `W32` (`PROVISIONAL_CANDIDATE — NOT_FINAL_SELECTION`) là **`random_forest_a_after_tuning`** với `Val AP = 0.216009` (`+0.107012` so với Dummy `0.108997`), `ROC-AUC = 0.626193`, `Brier = 0.093723`, `Opt F1+ = 0.263716` tại ngưỡng `0.154767`.
- **Khác biệt CV vs Validation & `EXP-PROP-02`:** Trên CV 5 folds, `Feature Set B` vượt `Set A` ở cả 4 họ (`RF B` đạt `CV Mean AP = 0.273981`), nhưng trên `Effective Validation`, `Set A` nhỉnh hơn ở `RF`, `LGBM`, `LogReg` — cung cấp cơ sở thực nghiệm trung thực cho Controlled Ablation ở TASK 09 ([EXP_02_PRE_TEST_LOCK_PROPOSAL.md](file:///D:/olist-delivery-delay-risk-analysis/doc/experiments/EXP_02_PRE_TEST_LOCK_PROPOSAL.md)).
- **Kiểm chứng & An toàn:** `16/16` reload parity `PASS`, `16/16` inference smoke test `PASS`, tái lập tập con `12/12 PASS`, toàn bộ `26` báo cáo đầy đủ và `pytest` sẵn sàng nghiệm thu.
