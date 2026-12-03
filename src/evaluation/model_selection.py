"""Pre-Test Main Model Selection Decision Record (TASK 08.3 / DEC-038 / W46)."""

from __future__ import annotations

import pandas as pd

from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def write_main_model_selection_decision() -> str:
    """Create doc/experiments/MAIN_MODEL_SELECTION_DECISION.md BEFORE Test is ever unlocked."""
    mc_cfg = load_yaml_config("configs/main_model_config.yaml")["main_model"]
    rank_df = pd.read_csv(resolve_project_path("artifacts/tables/final_evaluation/w46_unrounded_selection_verification.csv"))

    top5 = rank_df.head(5)
    rows_md = []
    for _, r in top5.iterrows():
        rows_md.append(
            f"| {int(r['Verified_Unrounded_Rank'])} | `{r['Model_ID']}` | {r['Feature_Set']} | {r['Training_Stage']} | "
            f"{r['Val_AP']:.8f} | {r['Val_ROC_AUC']:.6f} | {r['Val_Brier_Score']:.6f} | "
            f"{r['Val_F1_Pos']:.6f} | {r['Val_Recall_Pos']:.6f} | {r['Val_Precision_Pos']:.6f} | {r['Optimized_Threshold']:.8f} |"
        )
    table_md = "\n".join(rows_md)

    content = f"""# QUYẾT ĐỊNH CHỌN VÀ KHÓA MAIN MODEL TRƯỚC KHI MỞ TEST (`DEC-038` / `W46`)

- **Trạng thái Test tại thời điểm lập quyết định:** `TEST_LOCKED` (chưa đọc bất kỳ đặc trưng hay nhãn nào của tập Test `14,171` đơn).
- **Mô hình chính được chọn (`Main Model`):** **`{mc_cfg['model_id']}`** (`{mc_cfg['candidate_id']}`)
- **Đặc trưng sử dụng:** `Feature Set {mc_cfg['feature_set']}` (`{mc_cfg['n_input_features']}` Base Features -> `{mc_cfg['n_transformed_features']}` transformed features)
- **Phương án huấn luyện:** `{mc_cfg['refit_option']}` (không refit `Train+Validation`, không calibration bổ sung)
- **Ngưỡng triển khai chính (`DEC-041`):** `{mc_cfg['thresholds']['deployed_default']}` (tối ưu `F1+` trên `Effective Validation`, quy tắc `score >= threshold`)
- **Artifact nguồn:** `{mc_cfg['source_pipeline_path']}` (SHA-256: `{mc_cfg['source_pipeline_sha256']}`, dung lượng `{mc_cfg['source_size_bytes']:,}` bytes)

---

## 1. Bảng xếp hạng không làm tròn trên Effective Validation (`11,560` đơn — Top 5 / 16 ứng viên)

| Hạng | Model_ID | Feature Set | Stage | Val AP (Primary) | Val ROC-AUC | Val Brier | Opt F1+ | Opt Recall+ | Opt Precision+ | Opt Threshold |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
{table_md}

---

## 2. Luận chứng lựa chọn theo tiêu chuẩn thực nghiệm đã khóa (`DEC-032` / `W32`)

1. **Dẫn đầu tuyệt đối theo metric chính (`Average Precision` không làm tròn):**
   - `random_forest_a_after_tuning` đạt `Val AP = {rank_df.loc[0, 'Val_AP']:.16f}`, cao nhất toàn bộ 16 ứng viên (`> {rank_df.loc[1, 'Model_ID']}` với mức chênh `+{rank_df.loc[0, 'Val_AP'] - rank_df.loc[1, 'Val_AP']:.8f}` và `> {rank_df.loc[2, 'Model_ID']}` với mức chênh `+{rank_df.loc[0, 'Val_AP'] - rank_df.loc[2, 'Val_AP']:.8f}`), vượt Baseline Dummy (`0.10899654`) `+0.107012` (`+98.18%` tương đối).
2. **Cân bằng phân biệt xác suất và hiệu chuẩn (`Brier` & `F1+`):**
   - `Val Brier = {rank_df.loc[0, 'Val_Brier_Score']:.6f}` thấp thứ hai chỉ sau `LightGBM A` (`0.093451`), đạt `Opt F1+ = {rank_df.loc[0, 'Val_F1_Pos']:.6f}`, `Recall+ = {rank_df.loc[0, 'Val_Recall_Pos']:.6f}`, `Precision+ = {rank_df.loc[0, 'Val_Precision_Pos']:.6f}`, tỷ lệ cảnh báo hợp lý (`17.64%`).
3. **Tính độc lập và công bằng cho `EXP-PROP-02` (`Feature Set A` vs `Feature Set B`):**
   - Chọn `Feature Set A` (`66` đặc trưng cơ bản không phụ thuộc event store lịch sử) giữ cho Main Model gọn (`21.74 MB`), dễ vận hành, đồng thời đảm bảo `EXP-PROP-02` so sánh sòng phẳng tác động thực tế của đặc trưng lịch sử (`A -> B1/B2/B3`) từ chính baseline tốt nhất trên Tập A.
4. **Hội tụ và ổn định (`W45`):**
   - Mô hình Random Forest hội tụ sạch (`0` cảnh báo, `300` cây, `max_depth=16`, `unweighted`), không mắc cảnh báo hội tụ như `logistic_regression_b_after_tuning` (`n_iter=1000` ở Outer Fit).

---

## 3. Cam kết bất biến sau khi mở Test (`NO_TEST_SELECTION_LEAKAGE`)

- Toàn bộ pipeline, trọng số, Feature Set A (`66` cột) và ngưỡng `0.1547673640213468` được **khóa vĩnh viễn trước khi đọc Test**.
- Trong mọi kịch bản kết quả trên Test, **tuyệt đối không thay đổi Main Model**, không hiệu chỉnh threshold theo Test và không refit lại mô hình trên `Train + Validation`.
"""
    out_p = resolve_project_path("doc/experiments/MAIN_MODEL_SELECTION_DECISION.md")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(content, encoding="utf-8")
    return str(out_p)
