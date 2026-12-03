"""5-Fold Expanding Window Cross-Validation for Dummy Classifier Baseline (TASK 06.11 & W31)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.evaluation.model_evaluator import evaluate_binary_classifier
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.preprocessing.pipeline_factory import build_model_pipeline
from src.training.experiment_runner import fit_and_time_model, predict_and_time_scores
from src.utils.paths import resolve_project_path


def run_baseline_expanding_cv(
    *,
    feature_df: pd.DataFrame,
    feature_cols: list[str],
    all_b_cols: list[str],
    targets_df: pd.DataFrame,
    split_reg: pd.DataFrame,
) -> dict[str, Any]:
    """Execute 5-fold Expanding Window CV fitting fresh Fold Train DummyClassifier(strategy='prior')."""
    cv_assign = pd.read_parquet(resolve_project_path("data/processed/splits/cv_fold_assignments.parquet"))
    cv_meta_summary = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/cv_label_purging_summary.csv"))

    # Strict Nominal Train CV universe + verify zero CV IDs come from Validation/Test
    nom_map = split_reg.set_index("order_id")["nominal_split"]
    cv_splits = nom_map.loc[cv_assign["order_id"].to_numpy()]
    if (cv_splits != "Train").any():
        raise ValueError("CV universe must be strictly subset of Nominal Train (zero Validation/Test contamination).")

    merged_base = (
        split_reg.loc[split_reg["nominal_split"] == "Train", ["order_id", "nominal_split", "prediction_timestamp"]]
        .merge(targets_df[["order_id", "target_low_review", "label_available_at"]], on="order_id", how="left", validate="one_to_one")
        .merge(feature_df[["order_id"] + feature_cols], on="order_id", how="left", validate="one_to_one")
    )
    idx_lookup = merged_base.set_index("order_id", drop=False)

    fold_rows: list[dict[str, Any]] = []
    prior_rows: list[dict[str, Any]] = []
    theory_rows: list[dict[str, Any]] = []
    oof_chunks: list[pd.DataFrame] = []
    long_chunks: list[pd.DataFrame] = []

    for fid in sorted(cv_assign["fold_id"].unique()):
        f_assign = cv_assign[cv_assign["fold_id"] == fid]
        tr_ids = f_assign.loc[f_assign["role"] == "Fold_Train_Effective", "order_id"].to_numpy()
        va_ids = f_assign.loc[f_assign["role"] == "Fold_Val_Effective", "order_id"].to_numpy()

        # Verify zero overlap & strict temporal precedence
        if set(tr_ids) & set(va_ids):
            raise ValueError(f"Fold {fid} has overlap between Fold_Train_Effective and Fold_Val_Effective")

        tr_slice = idx_lookup.loc[tr_ids]
        va_slice = idx_lookup.loc[va_ids]
        tr_max_ts = pd.to_datetime(tr_slice["prediction_timestamp"]).max()
        va_min_ts = pd.to_datetime(va_slice["prediction_timestamp"]).min()
        if not (tr_max_ts < va_min_ts):
            raise ValueError(f"Fold {fid} violates temporal order: train_max={tr_max_ts}, val_min={va_min_ts}")

        # Verify label availability & cutoff metadata from TASK 05 CV table
        meta_row = cv_meta_summary.loc[cv_meta_summary["Fold_ID"] == int(fid)].iloc[0]
        cutoff_ts = pd.Timestamp(meta_row["Train_Label_Cutoff"])
        if not (pd.to_datetime(tr_slice["label_available_at"]) < cutoff_ts).all():
            raise ValueError(f"Fold {fid} Train contains labels not strictly before {cutoff_ts}")

        X_ftr = prepare_X_for_sklearn(tr_slice[feature_cols], feature_cols)
        y_ftr = tr_slice["target_low_review"].to_numpy(dtype="int64")
        X_fva = prepare_X_for_sklearn(va_slice[feature_cols], feature_cols)
        y_fva = va_slice["target_low_review"].to_numpy(dtype="int64")

        # Fit fresh Fold-Train-only DummyClassifier(strategy='prior', random_state=42)
        fold_model = build_model_pipeline("dummy_prior", "A", all_b_cols)
        fold_model, fit_sec = fit_and_time_model(fold_model, X_ftr, y_ftr)
        scores_fva, inf_sec = predict_and_time_scores(fold_model, X_fva, positive_label=1)

        uniq_scores = np.unique(scores_fva)
        if len(uniq_scores) != 1:
            raise ValueError(f"Fold {fid} Dummy prior score must be constant, got {len(uniq_scores)} unique values")

        eval_f = evaluate_binary_classifier(
            y_fva,
            scores_fva,
            experiment_id="EXP-BASELINE-PRIOR-CV",
            model_id="dummy_prior",
            model_name="Dummy Classifier (Prior)",
            model_family="DUMMY_BASELINE",
            feature_set="A",
            evaluation_population="CV_Fold_Val_Effective",
            evaluation_cutoff=str(meta_row["Val_Label_Cutoff"]),
            fold_id=str(fid),
            threshold_protocol="reference_0.50",
            threshold=0.50,
            fit_time_sec=fit_sec,
            inference_time_sec=inf_sec,
            source_artifact="artifacts/predictions/baseline/baseline_oof_predictions.parquet",
        )
        long_chunks.append(eval_f["long_df"])
        sm = eval_f["summary"]

        p_train = float(y_ftr.mean())
        p_val = float(y_fva.mean())
        purge_rate_pct = float(meta_row["Val_Purged_Rate"]) * 100.0
        is_fold5 = int(fid) == 5

        fold_rows.append(
            {
                "Fold_ID": int(fid),
                "Train_Nominal_Count": int(meta_row["Train_Nominal"]),
                "Train_Effective_Count": int(len(y_ftr)),
                "Train_Purged_Count": int(meta_row["Train_Purged"]),
                "Val_Nominal_Count": int(meta_row["Val_Nominal"]),
                "Val_Effective_Count": int(len(y_fva)),
                "Val_Purged_Count": int(meta_row["Val_Purged"]),
                "Purge_Rate_Val_Pct": purge_rate_pct,
                "Train_Positive_Count": int(y_ftr.sum()),
                "Train_Class_Prior": p_train,
                "Val_Positive_Count": int(y_fva.sum()),
                "Val_Positive_Rate": p_val,
                "Predicted_Score_Unique": float(uniq_scores[0]),
                "Threshold_Ref": 0.50,
                "Accuracy": float(sm["accuracy"]),
                "Balanced_Accuracy": float(sm["balanced_accuracy"]),
                "Average_Precision": float(sm["average_precision"]),
                "ROC_AUC": float(sm["roc_auc"]),
                "Brier_Score": float(sm["brier_score"]),
                "Log_Loss": float(sm["log_loss"]),
                "Recall_Positive": float(sm["recall_positive"]),
                "Precision_Positive": float(sm["precision_positive"]) if not np.isnan(sm["precision_positive"]) else np.nan,
                "Precision_Status": "DEFINED" if not np.isnan(sm["precision_positive"]) else "UNDEFINED_ZERO_PRED_POS",
                "F1_Positive": float(sm["f1_positive"]),
                "Macro_F1": float(sm["macro_f1"]),
                "Weighted_F1": float(sm["weighted_f1"]),
                "Specificity": float(sm["specificity"]),
                "FPR": float(sm["false_positive_rate"]),
                "FNR": float(sm["false_negative_rate"]),
                "TN": int(sm["tn"]),
                "FP": int(sm["fp"]),
                "FN": int(sm["fn"]),
                "TP": int(sm["tp"]),
                "Fold_Train_Max_Timestamp": str(tr_max_ts),
                "Fold_Val_Min_Timestamp": str(va_min_ts),
                "Fold_Cutoff_Timestamp": str(meta_row["Train_Label_Cutoff"]),
                "Fit_Time_Sec": fit_sec,
                "Fold5_Special_Purge_Note": (
                    f"W31 verified: Fold 5 Val_Purged={int(meta_row['Val_Purged']):,} ({purge_rate_pct:.2f}% due to C_val cutoff); preserved without altering split"
                    if is_fold5
                    else "Standard expanding CV fold"
                ),
            }
        )

        clf_fold = fold_model.named_steps["classifier"]
        prior_rows.append(
            {
                "Fold_ID": int(fid),
                "Train_Effective_Count": int(len(y_ftr)),
                "Train_Positive_Count": int(y_ftr.sum()),
                "Train_Class_Prior": p_train,
                "Dummy_Classes_Order": str(clf_fold.classes_.tolist()),
                "Dummy_Class_Prior_Attr": float(clf_fold.class_prior_[clf_fold.classes_.tolist().index(1)]),
                "Val_Effective_Count": int(len(y_fva)),
                "Val_Positive_Count": int(y_fva.sum()),
                "Val_Positive_Rate": p_val,
                "Prior_Minus_Val_Rate": float(p_train - p_val),
            }
        )

        # Independent mathematical verification per fold
        theo_ap = p_val
        theo_roc = 0.5
        theo_brier = float(p_val * ((1.0 - p_train) ** 2) + (1.0 - p_val) * (p_train ** 2))
        theo_logloss = float(-(p_val * np.log(p_train) + (1.0 - p_val) * np.log(1.0 - p_train)))
        for m_name, emp_v, theo_v in [
            ("Predicted_Score", float(uniq_scores[0]), p_train),
            ("Average_Precision", float(sm["average_precision"]), theo_ap),
            ("ROC_AUC", float(sm["roc_auc"]), theo_roc),
            ("Brier_Score", float(sm["brier_score"]), theo_brier),
            ("Log_Loss", float(sm["log_loss"]), theo_logloss),
        ]:
            diff = abs(emp_v - theo_v)
            theory_rows.append(
                {
                    "Fold_ID": int(fid),
                    "Metric_Name": m_name,
                    "Empirical_Value": emp_v,
                    "Theoretical_Value": theo_v,
                    "Abs_Diff": diff,
                    "Status": "PASS" if diff < 1e-12 else "FAIL",
                }
            )

        oof_chunks.append(
            pd.DataFrame(
                {
                    "fold_id": int(fid),
                    "order_id": va_slice["order_id"].to_numpy(),
                    "prediction_timestamp": va_slice["prediction_timestamp"].to_numpy(),
                    "y_true": y_fva,
                    "y_score_prior": scores_fva,
                    "y_pred_ref_050": (scores_fva >= 0.50).astype("int64"),
                    "fold_train_prior": p_train,
                }
            )
        )

    fold_df = pd.DataFrame(fold_rows)
    prior_df = pd.DataFrame(prior_rows)
    theory_df = pd.DataFrame(theory_rows)
    oof_df = pd.concat(oof_chunks, ignore_index=True)

    # CV Summary Mean +/- Std + Min/Max across 5 folds
    sum_metrics = [
        "Average_Precision", "ROC_AUC", "Brier_Score", "Log_Loss",
        "Accuracy", "Balanced_Accuracy", "Recall_Positive", "F1_Positive",
        "Macro_F1", "Weighted_F1", "Specificity", "FPR", "FNR",
        "Train_Class_Prior", "Val_Positive_Rate",
    ]
    sum_rows = []
    for col in sum_metrics:
        vals = fold_df[col].to_numpy(dtype="float64")
        sum_rows.append(
            {
                "Metric_Name": col,
                "N_Folds": int(len(vals)),
                "Mean": float(np.mean(vals)),
                "Std": float(np.std(vals, ddof=1)),
                "Min": float(np.min(vals)),
                "Max": float(np.max(vals)),
                "Fold_Values": ";".join(f"{v:.6f}" for v in vals),
            }
        )
    summary_df = pd.DataFrame(sum_rows)

    # Export to artifacts/predictions/baseline, artifacts/metrics/baseline, artifacts/tables/baseline
    pred_dir = resolve_project_path("artifacts/predictions/baseline")
    met_dir = resolve_project_path("artifacts/metrics/baseline")
    tbl_dir = resolve_project_path("artifacts/tables/baseline")
    for d in (pred_dir, met_dir, tbl_dir):
        d.mkdir(parents=True, exist_ok=True)

    oof_df.to_parquet(pred_dir / "baseline_oof_predictions.parquet", index=False)
    fold_df.to_csv(met_dir / "baseline_cv_fold_metrics.csv", index=False, encoding="utf-8")
    fold_df.to_csv(tbl_dir / "baseline_cv_fold_metrics.csv", index=False, encoding="utf-8")
    summary_df.to_csv(met_dir / "baseline_cv_summary.csv", index=False, encoding="utf-8")
    summary_df.to_csv(tbl_dir / "baseline_cv_summary.csv", index=False, encoding="utf-8")
    prior_df.to_csv(tbl_dir / "baseline_cv_class_prior.csv", index=False, encoding="utf-8")
    theory_df.to_csv(tbl_dir / "baseline_cv_theoretical_verification.csv", index=False, encoding="utf-8")

    return {
        "fold_df": fold_df,
        "summary_df": summary_df,
        "prior_df": prior_df,
        "theory_df": theory_df,
        "oof_df": oof_df,
        "long_cv_df": pd.concat(long_chunks, ignore_index=True),
    }
