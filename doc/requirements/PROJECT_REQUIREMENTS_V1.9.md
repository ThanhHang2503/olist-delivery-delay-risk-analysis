# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V1.9

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (V1.1–V1.8) và phê duyệt bổ sung nghiệm thu `TASK 07`, `DEC-038..DEC-041` cùng `W43–W49` cho `TASK 08`**.

> Lưu ý: Bản V1.9 bảo toàn nguyên vẹn toàn bộ các phiên bản V1.1–V1.8 cùng các báo cáo lịch sử đã nghiệm thu `TASK 00–07`.

---

## Phụ lục Quyết định kỹ thuật phê duyệt cho TASK 08

1. **DEC-038 — Lựa chọn Main Model chính thức (`Random Forest A — After Tuning`):**
   - `Model_ID`: `random_forest_a_after_tuning` (`RAND_A_19_4a7180`, 66 Base Features, unweighted, `Val AP = 0.2160085351015884`, `ROC-AUC = 0.6261931730621051`, `Brier = 0.09372272508968248`, `Opt F1+ = 0.2637162776598969`, `Recall+ = 0.34523809523809523`, `Precision+ = 0.213339872486513`, `Opt Threshold = 0.1547673640213468`, size `21,739,115` bytes).
   - Nguyên tắc bất biến: không thay đổi Main Model nếu mô hình khác có chỉ số cao hơn trên Test.

2. **DEC-039 — Danh sách đánh giá Test có kiểm soát (`17` trạng thái + `B1/B2`):**
   - Khóa trước Test toàn bộ `17` trạng thái mô hình chính thức (`dummy_prior` + `16` ứng viên before/after của 4 họ × Feature Set A/B) cùng hai mô hình Controlled Ablation `B1` (`82`) và `B2` (`77`).
   - Mọi bảng xếp hạng trên Test được gắn nhãn `DESCRIPTIVE_TEST_RANKING_ONLY`.

3. **DEC-040 — Chuẩn bị & khóa Controlled Ablation `A/B1/B2/B3` trước khi mở Test:**
   - Giữ cố định bộ siêu tham số `RAND_A_19_4a7180` (`n_estimators=300, max_depth=16, min_samples_leaf=20, min_samples_split=10, max_features='sqrt', class_weight=None, n_jobs=4, random_state=42`) qua cả 4 biến thể `A (66)`, `B1 (82)`, `B2 (77)`, `B3 (93)`.
   - Huấn luyện mới duy nhất `B1` và `B2` trên `Effective Train (62,654)` (không dùng Test), tái sử dụng hợp lệ `random_forest_a_after_tuning` (`A`) và `random_forest_b_after_tuning` (`B3`) do đồng nhất 100% siêu tham số/seed/weighting, khóa `controlled_ablation_lock.json` trước khi đọc Test.

4. **DEC-041 — Khóa Pipeline, Threshold và Chống Data Leakage:**
   - Giữ nguyên Phương án A (`Effective Train`), sao chép nguyên vẹn byte `pipeline.joblib` của Main Model (trùng SHA-256), khóa ngưỡng `0.1547673640213468` (full precision float64), không calibrate bổ sung, không refit Train+Val, không tuning hay chọn threshold trên Test.

5. **Yêu cầu chuyển tiếp & khắc phục `W43–W49` trước khi mở Test:**
   - `W43`: Chạy full regression `pytest -v` (`>=83` pass) + `pip check` sạch trước khi mở Test.
   - `W44`: Đối soát minh bạch tổng số fit TASK 07 (`992` logged trong `tuning_budget_reconciliation.csv` + `10` subset reproducibility replays = `1,002`, tách biệt rõ khỏi ngân sách `888` theo `DEC-035`).
   - `W45`: Kiểm toán cảnh báo hội tụ `LogisticRegression` (`logistic_regression_b_after_tuning` Outer Fit `n_iter=1000`, `1` warning vs `0` warning ở 5 CV folds), không retrain/sửa mô hình đã duyệt.
   - `W46`: Xác minh quy tắc chọn không làm tròn (`W32`) và ghi nhận quyết định chọn trước Test tại `doc/experiments/MAIN_MODEL_SELECTION_DECISION.md`.
   - `W47`: Hoàn tất huấn luyện `B1/B2`, kiểm tra `A/B3`, khóa `EXP-PROP-02` tại `models/experiments/exp_prop_02/controlled_ablation_lock.json` trước khi mở Test.
   - `W48`: Bổ sung biểu đồ Confusion Matrix cho Feature Set A (`fig05_groupC_confusion_matrices_setA.png`) từ prediction đã khóa ở TASK 07 (không retrain) và bảo đảm đầy đủ Set A/Set B, `0.50` / `opt_f1` ở TASK 08.
   - `W49`: Đối chiếu toàn vẹn toàn bộ hash mô hình/preprocessor/schema/threshold/dataset/split/CV, trạng thái Git chỉ đọc (`.git/HEAD`, `.git/logs/HEAD = False`) và `TEST_ACCESS_LOG.csv` trước và sau Test.
