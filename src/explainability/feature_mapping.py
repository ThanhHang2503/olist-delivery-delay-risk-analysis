"""Exact 563 Transformed -> 66 Raw -> 8 Feature Groups Registry & Vietnamese Display Mapping (TASK 10.5)."""

from __future__ import annotations

from typing import Any

import pandas as pd

from src.explainability.explainability_config import load_locked_main_pipeline, load_task10_configs
from src.utils.paths import resolve_project_path


VIETNAMESE_DISPLAY_MAP: dict[str, tuple[str, str, str]] = {
    "purchase_month": ("Tháng đặt hàng", "Tháng (1-12)", "Tháng theo lịch tại T0 (order_purchase_timestamp)."),
    "purchase_day_of_week": ("Thứ đặt hàng", "Thứ (0-6)", "Thứ trong tuần lúc đặt hàng (0=Thứ Hai)."),
    "purchase_hour": ("Giờ đặt hàng", "Giờ (0-23)", "Giờ trong ngày lúc khách hàng đặt đơn."),
    "is_purchase_weekend": ("Cờ đặt cuối tuần", "Nhị phân (0/1)", "1 nếu đơn được đặt vào Thứ Bảy hoặc Chủ Nhật."),
    "approved_hour": ("Giờ duyệt đơn (T1)", "Giờ (0-23)", "Giờ tại thời điểm T1 = order_approved_at."),
    "approved_day_of_week": ("Thứ duyệt đơn (T1)", "Thứ (0-6)", "Thứ trong tuần tại T1 = order_approved_at."),
    "approval_time_hours": ("Thời gian duyệt đơn", "Giờ", "Chênh lệch từ T0 đến T1 (order_approved_at - purchase)."),
    "purchase_month_sin": ("Chu kỳ tháng (sin)", "[-1, 1]", "Mã hóa sin theo chu kỳ tháng đặt hàng."),
    "purchase_month_cos": ("Chu kỳ tháng (cos)", "[-1, 1]", "Mã hóa cos theo chu kỳ tháng đặt hàng."),
    "purchase_dow_sin": ("Chu kỳ thứ (sin)", "[-1, 1]", "Mã hóa sin theo chu kỳ thứ đặt hàng."),
    "purchase_dow_cos": ("Chu kỳ thứ (cos)", "[-1, 1]", "Mã hóa cos theo chu kỳ thứ đặt hàng."),
    "purchase_hour_sin": ("Chu kỳ giờ (sin)", "[-1, 1]", "Mã hóa sin theo chu kỳ giờ đặt hàng."),
    "purchase_hour_cos": ("Chu kỳ giờ (cos)", "[-1, 1]", "Mã hóa cos theo chu kỳ giờ đặt hàng."),
    "estimated_delivery_window_days": ("Thời hạn giao dự kiến (từ T0)", "Ngày", "Số ngày cam kết giao hàng tính từ T0."),
    "remaining_promised_delivery_time_at_t1_days": ("Thời hạn cam kết còn lại tại T1", "Ngày", "Số ngày còn lại từ T1 đến ngày giao dự kiến."),
    "estimated_delivery_day_of_week": ("Thứ giao dự kiến", "Thứ (0-6)", "Thứ trong tuần của ngày giao hàng dự kiến."),
    "n_items": ("Tổng số mặt hàng", "Item", "Số dòng sản phẩm (order_items) trong đơn hàng."),
    "n_distinct_products": ("Số sản phẩm khác nhau", "SKU", "Số product_id duy nhất trong giỏ hàng."),
    "n_distinct_sellers": ("Số người bán khác nhau", "Seller", "Số seller_id duy nhất thực hiện đơn."),
    "n_distinct_categories": ("Số danh mục khác nhau", "Danh mục", "Số nhóm ngành hàng khác nhau trong đơn."),
    "is_multi_seller": ("Cờ đơn đa người bán", "Nhị phân (0/1)", "1 nếu đơn gồm từ 2 seller trở lên."),
    "is_multi_category": ("Cờ đơn đa danh mục", "Nhị phân (0/1)", "1 nếu đơn gồm từ 2 danh mục trở lên."),
    "total_price": ("Tổng tiền hàng", "BRL", "Tổng giá trị sản phẩm (price) trong đơn hàng."),
    "total_freight": ("Tổng phí vận chuyển", "BRL", "Tổng phí vận chuyển (freight_value) của đơn."),
    "mean_item_price": ("Giá trung bình mỗi item", "BRL", "Trung bình giá bán trên mỗi dòng sản phẩm."),
    "min_item_price": ("Giá item thấp nhất", "BRL", "Giá bán thấp nhất trong đơn."),
    "max_item_price": ("Giá item cao nhất", "BRL", "Giá bán cao nhất trong đơn."),
    "primary_item_price": ("Giá item đại diện", "BRL", "Giá của mặt hàng chính trong đơn."),
    "freight_ratio": ("Tỷ lệ phí ship / giá hàng", "Tỷ lệ", "total_freight / total_price phản ánh gánh nặng cước vận chuyển."),
    "freight_per_item": ("Phí ship trên mỗi item", "BRL/item", "Phí vận chuyển bình quân trên mỗi mặt hàng."),
    "value_per_item": ("Giá trị bình quân mỗi item", "BRL/item", "Tổng tiền hàng chia cho số mặt hàng."),
    "total_payment_value": ("Tổng giá trị thanh toán", "BRL", "Tổng tiền ghi nhận ở bảng payments tại T1."),
    "payment_count": ("Số bút toán thanh toán", "Lần", "Số dòng thanh toán của đơn hàng."),
    "n_distinct_payment_types": ("Số phương thức thanh toán", "Loại", "Số hình thức thanh toán khác nhau đã dùng."),
    "max_payment_installments": ("Số kỳ trả góp tối đa", "Kỳ", "Số kỳ trả góp lớn nhất trong đơn."),
    "has_voucher": ("Cờ dùng voucher", "Nhị phân (0/1)", "1 nếu khách hàng có sử dụng voucher thanh toán."),
    "is_multi_payment_type": ("Cờ đa phương thức thanh toán", "Nhị phân (0/1)", "1 nếu dùng từ 2 hình thức thanh toán trở lên."),
    "primary_payment_type": ("Phương thức thanh toán chính", "Phân loại", "Hình thức thanh toán giá trị cao nhất (credit_card, boleto, ...)."),
    "total_product_weight_g": ("Tổng khối lượng sản phẩm", "Gram", "Tổng khối lượng (g) các sản phẩm có thông số."),
    "max_product_weight_g": ("Khối lượng sản phẩm lớn nhất", "Gram", "Khối lượng lớn nhất (g) trong đơn."),
    "total_product_volume_cm3": ("Tổng thể tích sản phẩm", "cm³", "Tổng thể tích (LxHxW cm³) các sản phẩm."),
    "max_product_volume_cm3": ("Thể tích sản phẩm lớn nhất", "cm³", "Thể tích lớn nhất (cm³) trong đơn."),
    "primary_category_english": ("Danh mục sản phẩm chính", "Phân loại", "Ngành hàng tiếng Anh của sản phẩm chính."),
    "weight_coverage_rate": ("Tỷ lệ đủ thông tin khối lượng", "Tỷ lệ [0,1]", "Tỷ lệ item trong đơn có trọng lượng hợp lệ."),
    "volume_coverage_rate": ("Tỷ lệ đủ thông tin thể tích", "Tỷ lệ [0,1]", "Tỷ lệ item trong đơn có kích thước hợp lệ."),
    "has_complete_weight": ("Cờ đủ 100% khối lượng", "Nhị phân (0/1)", "1 nếu mọi item đều có khối lượng hợp lệ."),
    "has_complete_volume": ("Cờ đủ 100% thể tích", "Nhị phân (0/1)", "1 nếu mọi item đều có thể tích hợp lệ."),
    "missing_weight_flag": ("Cờ thiếu khối lượng", "Nhị phân (0/1)", "1 nếu có item thiếu thông tin khối lượng."),
    "missing_volume_flag": ("Cờ thiếu thể tích", "Nhị phân (0/1)", "1 nếu có item thiếu thông tin thể tích."),
    "customer_state_clean": ("Bang khách hàng", "Bang (BR)", "Mã bang của khách hàng chuẩn hóa."),
    "primary_seller_state": ("Bang người bán chính", "Bang (BR)", "Mã bang của người bán đại diện."),
    "route_pair": ("Tuyến vận chuyển theo bang", "Tuyến (Seller→Cust)", "Cặp bang Người bán -> Khách hàng."),
    "is_interstate_route": ("Cờ tuyến liên bang", "Nhị phân (0/1)", "1 nếu bang người bán khác bang khách hàng."),
    "primary_seller_distance_km": ("Khoảng cách người bán chính", "km", "Khoảng cách Haversine (ZIP centroid proxy) của seller chính."),
    "min_seller_customer_distance_km": ("Khoảng cách tối thiểu", "km", "Khoảng cách Haversine nhỏ nhất trong đơn."),
    "max_seller_customer_distance_km": ("Khoảng cách tối đa", "km", "Khoảng cách Haversine lớn nhất trong đơn."),
    "mean_seller_customer_distance_km": ("Khoảng cách trung bình", "km", "Khoảng cách Haversine trung bình trong đơn."),
    "missing_distance_flag": ("Cờ thiếu tọa độ khoảng cách", "Nhị phân (0/1)", "1 nếu thiếu ZIP centroid hợp lệ."),
    "customer_has_valid_geo": ("Cờ khách hàng có tọa độ hợp lệ", "Nhị phân (0/1)", "1 nếu mã bưu chính khách hàng tra được tọa độ."),
    "customer_geo_high_dispersion": ("Cờ ZIP khách hàng phân tán cao", "Nhị phân (0/1)", "1 nếu độ phân tán ZIP > 0.5 độ."),
    "freight_per_kg": ("Phí ship trên mỗi kg", "BRL/kg", "Tỷ lệ total_freight trên tổng khối lượng (kg)."),
    "weight_per_item": ("Khối lượng trung bình mỗi item", "Gram/item", "Khối lượng bình quân trên mỗi mặt hàng."),
    "volume_per_item": ("Thể tích trung bình mỗi item", "cm³/item", "Thể tích bình quân trên mỗi mặt hàng."),
    "distance_x_weight_kg": ("Tương tác Khoảng cách × Khối lượng", "km·kg", "Tích khoảng cách và khối lượng hàng (kg)."),
    "distance_x_freight": ("Tương tác Khoảng cách × Phí ship", "km·BRL", "Tích khoảng cách và tổng phí vận chuyển."),
    "promised_days_per_100km": ("Số ngày hứa giao trên 100 km", "Ngày/100km", "Thời hạn giao dự kiến chuẩn hóa theo quãng đường."),
}


def build_feature_mapping_registries() -> dict[str, pd.DataFrame]:
    """Build exact 563 -> 66 -> 8 group mapping tables directly from locked preprocessor & lineage."""
    cfgs = load_task10_configs()
    pipe = load_locked_main_pipeline()
    prep = pipe.named_steps["preprocessor"]
    raw_cols: list[str] = list(cfgs["feature_schema"]["input_features"])
    raw_order = {c: i for i, c in enumerate(raw_cols)}

    lineage = pd.read_csv(resolve_project_path("data/metadata/model_feature_lineage.csv")).set_index("Feature_Name")
    type_reg = pd.read_csv(resolve_project_path("data/metadata/model_feature_type_registry.csv")).set_index("Feature_Name")

    # Extract exact transformer branch -> source column -> transformed output names from fitted ColumnTransformer
    trans_rows: list[dict[str, Any]] = []
    out_names = list(prep.get_feature_names_out())
    idx_cursor = 0
    for tr_name, tr_obj, tr_cols in prep.transformers_:
        if tr_obj == "drop" or tr_name == "remainder":
            continue
        col_list = list(tr_cols)
        if hasattr(tr_obj, "get_feature_names_out"):
            sub_names = list(tr_obj.get_feature_names_out(col_list))
        else:
            sub_names = [f"{c}" for c in col_list]

        # Inspect OneHotEncoder categories precisely if categorical branch
        from sklearn.preprocessing import OneHotEncoder
        ohe = None
        if hasattr(tr_obj, "named_steps"):
            for st_obj in tr_obj.named_steps.values():
                if isinstance(st_obj, OneHotEncoder):
                    ohe = st_obj
                    break
        elif isinstance(tr_obj, OneHotEncoder):
            ohe = tr_obj

        if ohe is not None:
            sub_idx = 0
            for c_raw, cats in zip(col_list, ohe.categories_):
                for cat_val in cats:
                    tname = out_names[idx_cursor]
                    if c_raw not in raw_order:
                        raise RuntimeError(f"Unmapped raw column in OHE: {c_raw}")
                    trans_rows.append(
                        {
                            "Transformed_Feature_Index": idx_cursor,
                            "Transformed_Feature_Name": tname,
                            "Raw_Feature_Name": c_raw,
                            "Feature_Group_ID": str(lineage.loc[c_raw, "Feature_Group_ID"]),
                            "Feature_Group": str(lineage.loc[c_raw, "Feature_Group_Name"]),
                            "Transformer_Name": tr_name,
                            "Transformation_Type": "OneHotEncoded_Category",
                            "Category_Value": str(cat_val),
                            "Input_Feature_Order": raw_order[c_raw],
                        }
                    )
                    idx_cursor += 1
                    sub_idx += 1
        else:
            for c_raw in col_list:
                tname = out_names[idx_cursor]
                if c_raw not in raw_order:
                    raise RuntimeError(f"Unmapped raw column in numeric/binary branch: {c_raw}")
                trans_rows.append(
                    {
                        "Transformed_Feature_Index": idx_cursor,
                        "Transformed_Feature_Name": tname,
                        "Raw_Feature_Name": c_raw,
                        "Feature_Group_ID": str(lineage.loc[c_raw, "Feature_Group_ID"]),
                        "Feature_Group": str(lineage.loc[c_raw, "Feature_Group_Name"]),
                        "Transformer_Name": tr_name,
                        "Transformation_Type": "Binary_Passthrough" if "bin" in tr_name else "Numeric_MedianImpute_Tree",
                        "Category_Value": "NA",
                        "Input_Feature_Order": raw_order[c_raw],
                    }
                )
                idx_cursor += 1

    if idx_cursor != len(out_names) or len(trans_rows) != 563:
        raise RuntimeError(f"Transformed mapping count mismatch: cursor={idx_cursor}, expected={len(out_names)} / 563")

    tmap_df = pd.DataFrame(trans_rows)

    # Raw 66 -> Group mapping & Vietnamese display registry
    raw_rows = []
    vi_rows = []
    t_counts = tmap_df.groupby("Raw_Feature_Name").size().to_dict()
    for i, c in enumerate(raw_cols):
        gid = str(lineage.loc[c, "Feature_Group_ID"])
        gname = str(lineage.loc[c, "Feature_Group_Name"])
        vi_lbl, vi_unit, vi_desc = VIETNAMESE_DISPLAY_MAP.get(c, (c, str(type_reg.loc[c, "Unit"]), str(lineage.loc[c, "Formula_Summary"])))
        raw_rows.append(
            {
                "Input_Feature_Order": i,
                "Raw_Feature_Name": c,
                "Feature_Group_ID": gid,
                "Feature_Group": gname,
                "Transformed_Column_Count": int(t_counts[c]),
                "Semantic_Type": str(type_reg.loc[c, "Semantic_Type"]),
                "Availability_Status": str(type_reg.loc[c, "Availability_Status"]),
                "Missing_Strategy": str(type_reg.loc[c, "Missing_Strategy"]),
            }
        )
        vi_rows.append(
            {
                "Raw_Feature_Name": c,
                "Vietnamese_Label": vi_lbl,
                "Unit": vi_unit,
                "Business_Description": vi_desc,
                "Feature_Group_ID": gid,
                "Feature_Group": gname,
                "Availability_At_T1": str(lineage.loc[c, "Availability_At_T1"]),
                "Data_Type": str(type_reg.loc[c, "Data_Type"]),
                "Missing_Display_Rule": "Không có giá trị (dùng trung vị tập Train khi dự báo)" if str(type_reg.loc[c, "Semantic_Type"]) != "Categorical" else "Không xác định (__MISSING__)",
                "Category_Handling": str(type_reg.loc[c, "Encoding_Required"]),
            }
        )

    rmap_df = pd.DataFrame(raw_rows)
    vi_df = pd.DataFrame(vi_rows)

    ver_df = pd.DataFrame(
        [
            {"Check": "Transformed_Count_Exact_563", "Expected": 563, "Observed": len(tmap_df), "Status": "PASS" if len(tmap_df) == 563 else "FAIL"},
            {"Check": "Raw_Features_Exact_66", "Expected": 66, "Observed": tmap_df["Raw_Feature_Name"].nunique(), "Status": "PASS" if tmap_df["Raw_Feature_Name"].nunique() == 66 else "FAIL"},
            {"Check": "Feature_Groups_Exact_8", "Expected": 8, "Observed": rmap_df["Feature_Group_ID"].nunique(), "Status": "PASS" if rmap_df["Feature_Group_ID"].nunique() == 8 else "FAIL"},
            {"Check": "Unique_Transformed_Indices", "Expected": 563, "Observed": tmap_df["Transformed_Feature_Index"].nunique(), "Status": "PASS" if tmap_df["Transformed_Feature_Index"].nunique() == 563 else "FAIL"},
            {"Check": "Sum_Transformed_Counts_Equals_563", "Expected": 563, "Observed": int(rmap_df["Transformed_Column_Count"].sum()), "Status": "PASS" if int(rmap_df["Transformed_Column_Count"].sum()) == 563 else "FAIL"},
        ]
    )

    out_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["feature_mapping_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    tmap_df.to_csv(out_dir / "transformed_to_raw_feature_mapping.csv", index=False, encoding="utf-8")
    rmap_df.to_csv(out_dir / "raw_feature_group_mapping.csv", index=False, encoding="utf-8")
    vi_df.to_csv(out_dir / "vietnamese_feature_display_registry.csv", index=False, encoding="utf-8")
    ver_df.to_csv(out_dir / "feature_mapping_verification.csv", index=False, encoding="utf-8")
    return {"transformed": tmap_df, "raw": rmap_df, "vietnamese": vi_df, "verification": ver_df}
