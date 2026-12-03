# 09 — FEATURE SCHEMA & FEATURE GROUP REGISTRY REPORT (TASK 05.11)

Xem từ điển kiểu & chiến lược từng cột tại [model_feature_type_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/model_feature_type_registry.csv), cấu trúc nhóm tại [feature_group_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_group_registry.csv), và sơ đồ [06_feature_set_ab_architecture.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/06_feature_set_ab_architecture.png).

## 1. Các bộ đặc trưng (`Feature Set A`, `B1`, `B2`, `B3/B`)

Sử dụng chung một hàm lọc cột (`get_feature_columns_for_set`) trên cùng quần thể `94,472` đơn và cùng `Split Registry`:

| Mã bộ | Thành phần | Số đặc trưng | Số chiều sau `OHE` (Eff. Train) | Mục đích |
|---|---|---:|---:|---|
| **`A`** | Base `T1` Features | `66` | `563` | Control Group (`EXP-PROP-02`) |
| **`B1`** | Base + Seller PIT (`16`) | `82` | Truy xuất động | Ablation Seller History (TASK 09) |
| **`B2`** | Base + Route PIT (`11`) | `77` | Truy xuất động | Ablation Route History (TASK 09) |
| **`B` / `B3`** | Base + Seller (`16`) + Route (`11`) | `93` | `590` | Experimental Group đầy đủ |

## 2. Phân vai trò ngữ nghĩa cho Preprocessing (`93` cột)

- **Categorical (`5` cột):** `customer_state_clean`, `primary_seller_state`, `route_pair`, `primary_category_english`, `primary_payment_type` → Impute constant `'__MISSING__'` + `OneHotEncoder(handle_unknown="ignore")`.
- **Binary Flags (`19` cột trong Set B, `13` trong Set A) & Cyclical Sin/Cos (`6` cột):** Đã nằm trong `[0, 1]` hoặc `[-1, 1]` → Giữ passthrough (chỉ fallback median impute phòng thiếu đầu vào, **không** `StandardScaler`).
- **Continuous, Ratio & Count (`63` cột trong Set B; `42` cột trong Set A):** Median imputation + `StandardScaler(with_mean=False)` **riêng cho `LINEAR_PREPROCESSOR`**, không scaling cho mô hình cây (`TREE_PREPROCESSOR`). Tổng đối soát: `5 + 19 + 6 + 63 = 93` (Set B) và `5 + 13 + 6 + 42 = 66` (Set A).
- Không thực hiện feature selection dựa trên phân phối toàn giai đoạn.
