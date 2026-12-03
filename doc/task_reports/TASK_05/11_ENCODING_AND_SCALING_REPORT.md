# 11 — ENCODING & SCALING STRATEGY REPORT (TASK 05.13 & 05.14)

Xem chi tiết tại [encoding_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/encoding_summary.csv), [unknown_category_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/unknown_category_validation.csv), [scaling_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/scaling_summary.csv), [transformed_matrix_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/transformed_matrix_profile.csv) và biểu đồ [10_features_before_after_encoding.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/10_features_before_after_encoding.png), [11_sparse_matrix_density.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/11_sparse_matrix_density.png).

## 1. Chiến lược One-Hot Encoding trên `Effective Train` (`62,654` đơn)

Sử dụng `OneHotEncoder(handle_unknown="ignore", sparse_output=True, dtype=np.float64)` chỉ `fit` trên `Effective Train` (không học danh sách category hay target encoding từ toàn dataset/Test):

| Cột phân loại | Số nhóm trong `Effective Train` | Số nhóm trong `Effective Val` | Category mới chưa thấy ở Val (`Unseen`) | Xử lý tại transform |
|---|---:|---:|---:|---|
| `primary_payment_type` | `5` | `4` | `0` | `ignore` |
| `primary_category_english` | `73` | `70` | `1` (`portateis_cozinha_...`) | Zero vector (`PASS`) |
| `customer_state_clean` | `27` | `27` | `0` | `ignore` |
| `primary_seller_state` | `22` | `18` | `0` | `ignore` |
| `route_pair` | `375` | `233` | `14` (`CE -> MA`, `GO -> AC`, ...) | Zero vector (`PASS`) |
| **Tổng cột OHE** | **`502`** | — | **`15`** | **Không lỗi schema** |

- **Đối soát chiều sau Encoding:**
  - **`Feature Set A` (`66` gốc = `61` số + `5` phân loại):** `61 + 502` = **`563` cột** (trên `Effective Train`: `3,524,150` non-zeros, mật độ sparse `9.99%`, CSR sparse **`40.57 MB`** vs dense ước tính `269.12 MB`).
  - **`Feature Set B` (`93` gốc = `88` số + `5` phân loại):** `88 + 502` = **`590` cột** (trên `Effective Train`: `4,766,668` non-zeros, mật độ sparse `12.89%`, CSR sparse **`54.79 MB`** vs dense ước tính `282.03 MB`).
- Không áp dụng `rare_category_min_frequency` hoặc Target Encoding ngoài phạm vi đã duyệt.

## 2. Chiến lược Scaling tách bạch theo họ mô hình

- **Logistic Regression (`LINEAR_PREPROCESSOR`):** Áp dụng `StandardScaler(with_mean=False)` (tương thích ma trận thưa CSR, không mean-center làm mất tính thưa) chỉ trên các biến số liên tục/tỷ lệ/đếm (`42` cột ở Set A, `63` cột ở Set B). Các biến cờ nhị phân và biến tuần hoàn sin/cos (`19` ở Set A, `25` ở Set B) giữ nguyên miền giá trị không scaling.
- **Decision Tree, Random Forest, LightGBM (`TREE_PREPROCESSOR`):** **Không scaling (`0` cột scaled)** vì mô hình cây bất biến với biến đổi đơn điệu và cần giữ nguyên đơn vị nghiệp vụ (BRL, km, gram, giờ).
- Không áp dụng winsorization hoặc capping dựa trên toàn bộ dataset.
