# 05 — LABEL AVAILABILITY PURGING REPORT (`DEC-023` & `W23` — TASK 05.6)

Xem dữ liệu chi tiết tại [label_purging_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/label_purging_summary.csv), [train_validation_distribution.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/train_validation_distribution.csv), [train_validation_bias_after_purge.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/train_validation_bias_after_purge.csv), [split_registry.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/splits/split_registry.parquet) và biểu đồ [02_nominal_vs_effective_split.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/02_nominal_vs_effective_split.png), [03_label_availability_purging.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/03_label_availability_purging.png).

## 1. Quy tắc Purging (`DEC-023`) & Quần thể Danh nghĩa vs Hiệu lực

Mỗi đơn chỉ được phép tham gia fit/chọn mô hình trước cutoff $C$ khi thỏa đồng thời `prediction_timestamp < C AND label_available_at < C`. Các đơn bị loại khỏi bước fit/chọn **vẫn được giữ nguyên vẹn** trong `model_targets.parquet` và `purged_sample_registry.parquet`, không bị xóa khỏi nguồn và không chuyển sang split khác để bù số lượng.

| Tập dữ liệu | Cutoff $C$ | Nominal Count | Effective Count | Purged Count | Tỷ lệ Purge | Vai trò |
|---|---|---:|---:|---:|---:|---|
| **Outer Train** | `C_val = 2018-04-12 15:35:25` | `66,130` | **`62,654`** | **`3,476`** | `5.2563%` | Fit preprocessor & model trước Validation |
| **Outer Validation** | `C_test = 2018-06-19 08:56:46` | `14,171` | **`11,560`** | **`2,611`** | `18.4250%` | Lựa chọn mô hình, tuning & threshold |
| **Refit Candidates (Option B)** | `C_test = 2018-06-19 08:56:46` | `80,301` | **`77,642`** | **`2,659`** | `3.3113%` | Phương án refit sau khóa (TASK 08 nếu duyệt) |
| **Outer Test (Locked)** | Hồi cứu đến `2018-10-29 12:27:35` | `14,171` | `14,171` | `0` | `0.00%` | Chỉ dùng đánh giá hồi cứu ở TASK 08 (đang KHÓA) |

## 2. Phân tích Selection Bias sau Purge trên Train & Validation (Test không tham gia)

| Quần thể (Train / Validation ONLY) | Số đơn | Positive (`<=2`) | Negative (`>2`) | Positive Rate | Imbalance Ratio (`Neg/Pos`) | Mean Label Delay | Median Label Delay | Conflict Orders |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Train Nominal` | `66,130` | `9,241` | `56,889` | `13.9740%` | `6.1562` | `16.31d` | `14.03d` | `80` |
| `Train Effective (Purged)` | `62,654` | `8,505` | `54,149` | `13.5746%` | `6.3667` | `15.86d` | `13.90d` | `77` |
| `Train Purged Only` | `3,476` | `736` | `2,740` | **`21.1738%`** | `3.7228` | **`24.44d`** | **`18.25d`** | `3` |
| `Validation Nominal` | `14,171` | `1,541` | `12,630` | `10.8743%` | `8.1960` | `13.62d` | `11.75d` | `5` |
| `Validation Effective (Purged)` | `11,560` | `1,260` | `10,300` | `10.8997%` | `8.1746` | `12.96d` | `11.33d` | `5` |
| `Validation Purged Only` | `2,611` | `281` | `2,330` | `10.7622%` | `8.2918` | `16.52d` | `13.40d` | `0` |

> **Phát hiện quan trọng:** Trên Outer Train, `3,476` đơn có nhãn xuất hiện sau `C_val` có tỷ lệ positive cao rõ rệt (`21.17%` vs `13.57%`, `+7.60 pp`) và thời gian mở nhãn trung bình dài hơn (`24.44 ngày` vs `15.86 ngày`), do các đơn giao lâu/trễ thường hoàn tất nhận xét muộn hơn. Việc loại bỏ chúng trước `C_val` bảo vệ tính chân thực của thời điểm đánh giá, đồng thời giải thích vì sao `Option B` (`Refit` trên `77,642` đơn trước `C_test`) thu hồi lại được toàn bộ `3,428/3,476` đơn Train trễ nhãn đã chín trước mốc Test (chỉ còn `48` đơn Train + `2,611` đơn Val mở sau `C_test`).

## 3. Giới hạn Snapshot Review & Mốc kết thúc quan sát dữ liệu

- **Mốc lớn nhất thực tế quan sát trong `clean_orders.parquet`:**
  - `max(order_purchase_timestamp) = 2018-10-17 17:30:18` (đơn hợp lệ T1 cuối: `2018-08-29`)
  - `max(order_approved_at) = 2018-09-03 17:40:06`
  - `max(order_delivered_customer_date) = 2018-10-17 13:22:46`
  - `max(selected_review_creation_date) = 2018-08-31 00:00:00`
  - `max(selected_review_answer_timestamp) = 2018-10-29 12:27:35`
- **Giới hạn hồi cứu (`Label Revision`):** Việc chọn review mới nhất (`selected_review_*`) dựa trên snapshot cuối cùng của Olist. `DEC-023` bảo đảm thời điểm phản hồi của nhãn đã xuất hiện trước cutoff, nhưng ở hệ thống trực tuyến thực tế không thể biết trước liệu khách hàng có chỉnh sửa/gửi lại review mới hơn sau cutoff hay không; đồng thời cuối giai đoạn Test (`08/2018`) có hiệu ứng right-censoring đối với các đơn mất `>60–90` ngày mới phát sinh review.
