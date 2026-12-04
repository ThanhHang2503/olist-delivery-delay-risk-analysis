"""Local TreeSHAP Case Selection, Per-Order Attribution & TP/TN/FP/FN Error-Group Explainability (TASK 10.12-10.14)."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd

from src.explainability.explainability_config import load_task10_configs
from src.explainability.feature_mapping import build_feature_mapping_registries
from src.explainability.shap_aggregation import aggregate_shap_matrices
from src.explainability.shap_engine import LockedMainModelShapEngine
from src.explainability.shap_sampling import build_global_shap_sampling_plan
from src.explainability.shap_validation import compute_additivity_and_conservation
from src.utils.paths import resolve_project_path


def _select_local_case_registry() -> pd.DataFrame:
    """Lock >=20 deterministic Test cases reusing TASK 09's 8 What-if cases + missing/extra coverage."""
    cfgs = load_task10_configs()
    thr = float(cfgs["explainability"]["main_model"]["locked_threshold"])
    model_sha = str(cfgs["main_lock"]["main_model_joblib_sha256"])

    wi_cases = pd.read_csv(resolve_project_path("artifacts/whatif/whatif_case_registry.csv"))
    err_pop = pd.read_parquet(resolve_project_path("artifacts/error_analysis/main_model_test_error_population.parquet"))
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    want_cols = ["primary_category_english", "missing_distance_flag", "is_multi_seller", "total_price", "total_freight", "n_items"]
    add_cols = ["order_id"] + [c for c in want_cols if c not in err_pop.columns]
    ep = err_pop.merge(fa[add_cols], on="order_id", how="left", validate="one_to_one") if len(add_cols) > 1 else err_pop.copy()

    selected: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    def _add(row_ep: pd.Series, cid: str, reason: str, sc_id: str = "") -> None:
        oid = str(row_ep["order_id"])
        if oid in seen_ids:
            return
        seen_ids.add(oid)
        sc = float(row_ep["Y_Score_Main"])
        selected.append(
            {
                "Case_ID": cid,
                "Order_ID": oid,
                "Population": "Nominal_Test",
                "Selection_Reason": reason,
                "Error_Type": str(row_ep["Error_Type_OptF1"]),
                "Actual_Target": int(row_ep["y_true"]),
                "Original_Score": sc,
                "Locked_Threshold": thr,
                "Original_Prediction": int(row_ep["Y_Pred_Main_OptF1"]),
                "Binary_Alert_Label": "Có cảnh báo nguy cơ review thấp" if int(row_ep["Y_Pred_Main_OptF1"]) == 1 else "Không có cảnh báo nguy cơ review thấp",
                "Margin": sc - thr,
                "Scenario_ID": sc_id or "BASELINE_TEST_CASE",
                "Model_SHA256": model_sha,
                "Epistemic_Status": "POST_HOC_EXPLORATORY",
            }
        )

    ep_idx = ep.set_index("order_id", drop=False)
    # 1. Reuse all 8 TASK 09 What-if cases cleanly
    for _, r in wi_cases.iterrows():
        oid = str(r["Base_Order_ID"])
        _add(ep_idx.loc[oid], str(r["Case_ID"]), f"Reused TASK 09 What-If: {r['Selection_Reason']}", str(r["Case_ID"]))

    # 2. Ensure >=4 cases each in TP, TN, FP, FN plus unknown category, missing distance & multi-seller
    extra_specs = [
        ("CASE_09_TP_SECOND", ep[(ep["Error_Type_OptF1"] == "TP") & (~ep["order_id"].isin(seen_ids))].sort_values(["Y_Score_Main", "order_id"], ascending=[False, True]), "TP Additional High-Score Single/Multi"),
        ("CASE_10_TP_SINGLE", ep[(ep["Error_Type_OptF1"] == "TP") & (ep["is_multi_seller"] == 0) & (~ep["order_id"].isin(seen_ids))].sort_values(["Y_Score_Main", "order_id"], ascending=[False, True]), "TP Single-Seller High Score"),
        ("CASE_11_TP_NEAR2", ep[(ep["Error_Type_OptF1"] == "TP") & (~ep["order_id"].isin(seen_ids))].assign(_d=lambda d: (d["Y_Score_Main"] - thr).abs()).sort_values(["_d", "order_id"]), "TP Near-Threshold"),
        ("CASE_12_TN_LOW", ep[(ep["Error_Type_OptF1"] == "TN") & (~ep["order_id"].isin(seen_ids))].sort_values(["Y_Score_Main", "order_id"]), "TN Very Low Risk Score"),
        ("CASE_13_TN_NEAR", ep[(ep["Error_Type_OptF1"] == "TN") & (~ep["order_id"].isin(seen_ids))].assign(_d=lambda d: (d["Y_Score_Main"] - thr).abs()).sort_values(["_d", "order_id"]), "TN Near-Threshold Negative"),
        ("CASE_14_TN_TYPICAL", ep[(ep["Error_Type_OptF1"] == "TN") & (~ep["order_id"].isin(seen_ids))].sort_values("order_id"), "TN Typical Median-Band Order"),
        ("CASE_15_FP_MULTI", ep[(ep["Error_Type_OptF1"] == "FP") & (ep["is_multi_seller"] == 1) & (~ep["order_id"].isin(seen_ids))].sort_values(["Y_Score_Main", "order_id"], ascending=[False, True]), "FP Multi-Seller High Score"),
        ("CASE_16_FP_NEAR2", ep[(ep["Error_Type_OptF1"] == "FP") & (~ep["order_id"].isin(seen_ids))].assign(_d=lambda d: (d["Y_Score_Main"] - thr).abs()).sort_values(["_d", "order_id"]), "FP Near-Threshold Positive Alert"),
        ("CASE_17_FN_LATE_POST", ep[(ep["Error_Type_OptF1"] == "FN") & (ep["delivery_delay_days"] > 3) & (~ep["order_id"].isin(seen_ids))].sort_values(["delivery_delay_days", "order_id"], ascending=[False, True]), "FN Post-T1 Severe Late Delivery"),
        ("CASE_18_FN_NEAR2", ep[(ep["Error_Type_OptF1"] == "FN") & (~ep["order_id"].isin(seen_ids))].assign(_d=lambda d: (d["Y_Score_Main"] - thr).abs()).sort_values(["_d", "order_id"]), "FN Near-Threshold Missed Positive"),
        ("CASE_19_UNKNOWN_CAT", ep[(ep["primary_category_english"] == "unknown") & (~ep["order_id"].isin(seen_ids))].sort_values("order_id"), "Valid Unknown Product Category"),
        ("CASE_20_MISSING_DIST", ep[(ep["missing_distance_flag"] == 1) & (~ep["order_id"].isin(seen_ids))].sort_values("order_id"), "Valid Missing Distance Flag=1"),
    ]
    for cid, cand_df, reason in extra_specs:
        if len(cand_df) > 0:
            _add(cand_df.iloc[0], cid, reason)

    reg_df = pd.DataFrame(selected)
    out_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["local_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    reg_df.to_csv(out_dir / "local_case_registry.csv", index=False, encoding="utf-8")
    return reg_df


def run_local_shap_and_error_groups() -> dict[str, Any]:
    """Compute exact Local TreeSHAP for 20 locked cases + 200 balanced error-group diagnostic cases."""
    cfgs = load_task10_configs()
    thr = float(cfgs["explainability"]["main_model"]["locked_threshold"])
    local_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["local_dir"])
    local_dir.mkdir(parents=True, exist_ok=True)

    maps = build_feature_mapping_registries()
    tmap_df, raw_map_df, vi_df = maps["transformed"], maps["raw"], maps["vietnamese"]
    vi_idx = vi_df.set_index("Raw_Feature_Name")
    engine = LockedMainModelShapEngine()

    case_reg = _select_local_case_registry()
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    err_pop = pd.read_parquet(resolve_project_path("artifacts/error_analysis/main_model_test_error_population.parquet"))

    case_fa = case_reg[["Order_ID"]].merge(fa, left_on="Order_ID", right_on="order_id", how="left", validate="one_to_one")
    oids = case_reg["Order_ID"].astype(str).tolist()
    res = engine.explain_batched_resumable(case_fa, oids, cache_npz_path=local_dir / "local_20_cases_cache.npz", batch_size=20)
    agg = aggregate_shap_matrices(res["shap_563"], tmap_df, engine.raw_cols)

    add_row = compute_additivity_and_conservation(
        res["base_value"], res["probs"], res["shap_563"], agg["shap_66"], agg["shap_8"],
        "Local_20_Representative_Cases", tolerance=float(cfgs["shap"]["additivity_tolerance"]),
    )

    # Per-case raw & group contributions + dynamic Vietnamese explanation text
    raw_contrib_rows = []
    grp_contrib_rows = []
    sum_rows = []
    texts_json: list[dict[str, Any]] = []
    top_n = int(cfgs["shap"]["top_n_waterfall_features"])

    for i, c_row in case_reg.iterrows():
        cid = str(c_row["Case_ID"])
        oid = str(c_row["Order_ID"])
        score = float(res["probs"][i])
        base_v = float(res["base_value"])
        alert_v = int(score >= thr)
        s66 = agg["shap_66"][i]
        s8 = agg["shap_8"][i]
        abs_diff = abs((base_v + float(s66.sum())) - score)

        feat_vals = []
        for j, rname in enumerate(engine.raw_cols):
            val_raw = case_fa.iloc[i][rname]
            contrib = float(s66[j])
            vi_lbl = str(vi_idx.loc[rname, "Vietnamese_Label"])
            feat_vals.append((rname, vi_lbl, val_raw, contrib))
            raw_contrib_rows.append(
                {
                    "Case_ID": cid,
                    "Order_ID": oid,
                    "Error_Type": str(c_row["Error_Type"]),
                    "Raw_Feature_Name": rname,
                    "Vietnamese_Label": vi_lbl,
                    "Feature_Group_ID": str(raw_map_df.set_index("Raw_Feature_Name").loc[rname, "Feature_Group_ID"]),
                    "Feature_Value": str(val_raw),
                    "SHAP_Contribution": contrib,
                    "Abs_SHAP_Contribution": abs(contrib),
                    "Direction": "Tăng score" if contrib > 0 else ("Giảm score" if contrib < 0 else "Trung tính"),
                }
            )

        for gi, gid in enumerate(agg["group_ids"]):
            grp_contrib_rows.append(
                {
                    "Case_ID": cid,
                    "Order_ID": oid,
                    "Error_Type": str(c_row["Error_Type"]),
                    "Feature_Group_ID": gid,
                    "Feature_Group": agg["group_names"][gi],
                    "SHAP_Group_Contribution": float(s8[gi]),
                }
            )

        feat_sorted_abs = sorted(feat_vals, key=lambda x: abs(x[3]), reverse=True)
        top_feats = feat_sorted_abs[:top_n]
        other_contrib = float(sum(x[3] for x in feat_sorted_abs[top_n:]))
        pos_list = sorted([x for x in feat_vals if x[3] > 0], key=lambda x: x[3], reverse=True)[:5]
        neg_list = sorted([x for x in feat_vals if x[3] < 0], key=lambda x: x[3])[:5]

        pos_txt = "; ".join(f"{x[1]}={x[2]} ({x[3]:+.4f})" for x in pos_list[:3]) if pos_list else "Không đáng kể"
        neg_txt = "; ".join(f"{x[1]}={x[2]} ({x[3]:+.4f})" for x in neg_list[:3]) if neg_list else "Không đáng kể"
        alert_txt = "Có cảnh báo nguy cơ review thấp" if alert_v == 1 else "Không có cảnh báo nguy cơ review thấp (không đồng nghĩa chắc chắn an toàn)"
        summary_vi = (
            f"Đơn {oid} ({c_row['Error_Type']}): score={score:.4f} vs ngưỡng khóa={thr:.4f} -> {alert_txt}. "
            f"So với mức nền {base_v:.4f}, các yếu tố đóng góp đẩy score tăng gồm [{pos_txt}]; "
            f"các yếu tố kéo score giảm gồm [{neg_txt}]. Lưu ý: đây là đóng góp dự đoán tại T1, không phải quan hệ nhân quả."
        )

        sum_rows.append(
            {
                "Case_ID": cid,
                "Order_ID": oid,
                "Error_Type": str(c_row["Error_Type"]),
                "Actual_Target": int(c_row["Actual_Target"]),
                "Base_Value": base_v,
                "Probability_Score": score,
                "Frozen_Score_Expected": float(c_row["Original_Score"]),
                "Frozen_Score_Diff": abs(score - float(c_row["Original_Score"])),
                "Locked_Threshold": thr,
                "Alert": alert_v,
                "TopN_Contrib_Sum": float(sum(x[3] for x in top_feats)),
                "Other_Features_Contrib": other_contrib,
                "Reconciled_Score": float(base_v + sum(x[3] for x in top_feats) + other_contrib),
                "Additivity_Error": abs_diff,
                "Top_Positive_Contributors": pos_txt,
                "Top_Negative_Contributors": neg_txt,
            }
        )
        texts_json.append(
            {
                "Case_ID": cid,
                "Order_ID": oid,
                "Error_Type": str(c_row["Error_Type"]),
                "probability_score": score,
                "alert": alert_v,
                "threshold": thr,
                "base_value": base_v,
                "positive_contributors": [{"feature": x[0], "label_vi": x[1], "value": str(x[2]), "shap": float(x[3])} for x in pos_list],
                "negative_contributors": [{"feature": x[0], "label_vi": x[1], "value": str(x[2]), "shap": float(x[3])} for x in neg_list],
                "other_contribution": other_contrib,
                "additivity_error": abs_diff,
                "vietnamese_summary": summary_vi,
            }
        )

    raw_contrib_df = pd.DataFrame(raw_contrib_rows)
    grp_contrib_df = pd.DataFrame(grp_contrib_rows)
    sum_df = pd.DataFrame(sum_rows)

    # Save compact local_shap_values.parquet
    loc_pq = pd.DataFrame({"Case_ID": case_reg["Case_ID"], "order_id": oids, "Error_Type": case_reg["Error_Type"], "Base_Value": res["base_value"], "Prob_Class1": res["probs"]})
    for j, c in enumerate(engine.raw_cols):
        loc_pq[f"shap__{c}"] = agg["shap_66"][:, j]
    loc_pq.to_parquet(local_dir / "local_shap_values.parquet", index=False)

    # Also evaluate balanced 200 Error-Group Diagnostic sample (50 TP, 50 TN, 50 FP, 50 FN)
    plan = build_global_shap_sampling_plan()
    diag_df = plan["diag_df"]
    diag_ids = diag_df["order_id"].astype(str).tolist()
    d_res = engine.explain_batched_resumable(diag_df, diag_ids, cache_npz_path=local_dir / "error_diag_200_cache.npz", batch_size=100)
    d_agg = aggregate_shap_matrices(d_res["shap_563"], tmap_df, engine.raw_cols)
    d_add = compute_additivity_and_conservation(
        d_res["base_value"], d_res["probs"], d_res["shap_563"], d_agg["shap_66"], d_agg["shap_8"],
        "Error_Group_Diagnostic_200", tolerance=float(cfgs["shap"]["additivity_tolerance"]),
    )

    diag_meta = diag_df[["order_id"]].merge(
        err_pop[["order_id", "Error_Type_OptF1", "Y_Score_Main", "delivery_delay_days"]],
        on="order_id", how="left", validate="one_to_one",
    )
    eg_rows = []
    for et in ["TP", "TN", "FP", "FN"]:
        mask = (diag_meta["Error_Type_OptF1"] == et).to_numpy()
        s_sub = d_agg["shap_66"][mask]
        for j, rname in enumerate(engine.raw_cols):
            col = s_sub[:, j]
            eg_rows.append(
                {
                    "Error_Type": et,
                    "Sample_Size": int(mask.sum()),
                    "Raw_Feature_Name": rname,
                    "Vietnamese_Label": str(vi_idx.loc[rname, "Vietnamese_Label"]),
                    "Mean_Abs_SHAP": float(np.mean(np.abs(col))),
                    "Mean_Signed_SHAP": float(np.mean(col)),
                    "Mean_Score_Group": float(diag_meta.loc[mask, "Y_Score_Main"].mean()),
                    "PostOutcome_Median_Delay_Days_ContextOnly": float(diag_meta.loc[mask, "delivery_delay_days"].median()),
                    "Epistemic_Status": "POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test)",
                }
            )
    eg_df = pd.DataFrame(eg_rows)

    add_ver_df = pd.DataFrame([add_row, d_add])
    raw_contrib_df.to_csv(local_dir / "local_raw_contributions.csv", index=False, encoding="utf-8")
    grp_contrib_df.to_csv(local_dir / "local_group_contributions.csv", index=False, encoding="utf-8")
    sum_df.to_csv(local_dir / "local_case_summary.csv", index=False, encoding="utf-8")
    (local_dir / "local_explanation_text.json").write_text(json.dumps(texts_json, indent=2, ensure_ascii=False), encoding="utf-8")
    add_ver_df.to_csv(local_dir / "local_additivity_verification.csv", index=False, encoding="utf-8")
    eg_df.to_csv(local_dir / "local_error_group_comparison.csv", index=False, encoding="utf-8")

    if not (add_ver_df["Status"] == "PASS").all() or float(sum_df["Frozen_Score_Diff"].max()) >= 1e-12:
        raise RuntimeError("Local SHAP verification failed")
    return {"registry": case_reg, "summary": sum_df, "raw_contrib": raw_contrib_df, "group_contrib": grp_contrib_df, "error_groups": eg_df, "additivity": add_ver_df, "texts": texts_json}
