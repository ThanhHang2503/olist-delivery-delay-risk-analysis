"""Validated Output Schema Builder & Guard for DEC-047 Binary Alert + Explanation Payloads."""

from __future__ import annotations

from typing import Any


OFFICIAL_OUTPUT_SCHEMA: dict[str, Any] = {
    "schema_version": "2.1",
    "official_risk_policy": "BINARY_ALERT_WITH_PROBABILITY_SCORE",
    "official_three_tier_risk_bands": False,
    "locked_threshold": 0.1547673640213468,
    "required_top_keys": [
        "model_id",
        "model_version",
        "probability_score",
        "alert",
        "threshold",
        "official_risk_policy",
        "explanation",
        "limitations",
    ],
    "forbidden_official_keys": ["risk_band"],
}


def validate_prediction_explanation_output(payload: dict[str, Any]) -> None:
    """Ensure output complies strictly with DEC-047 Binary Alert schema and zero forbidden risk_band."""
    for key in OFFICIAL_OUTPUT_SCHEMA["required_top_keys"]:
        if key not in payload:
            raise ValueError(f"Missing required output field: {key}")
    for fkey in OFFICIAL_OUTPUT_SCHEMA["forbidden_official_keys"]:
        if fkey in payload:
            raise ValueError(f"Forbidden legacy key present under DEC-047: {fkey}")
    prob = float(payload["probability_score"])
    thr = float(payload["threshold"])
    alert = int(payload["alert"])
    if not (0.0 <= prob <= 1.0):
        raise ValueError(f"Probability score out of [0,1]: {prob}")
    if alert != int(prob >= thr):
        raise ValueError(f"Binary alert rule violated: prob={prob}, thr={thr}, alert={alert}")
    exp = payload["explanation"]
    if exp.get("status") == "AVAILABLE":
        if abs(float(exp["additivity_error"])) > 1e-5:
            raise ValueError(f"Explanation additivity error exceeded tolerance: {exp['additivity_error']}")
