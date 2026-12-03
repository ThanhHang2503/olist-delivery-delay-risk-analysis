# 17 — TEMPORAL SPLIT READINESS REPORT (TASK 04.17)

Xem dữ liệu đối soát đầy đủ tại [temporal_split_readiness.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/temporal_split_readiness.csv), [purchase_vs_prediction_time_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/purchase_vs_prediction_time_audit.csv), [temporal_label_availability_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/temporal_label_availability_audit.csv) và văn bản đề xuất tại [temporal_experiment_protocol_proposal.md](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/temporal_experiment_protocol_proposal.md).

> **Xác nhận phạm vi:** TASK 04 chỉ kiểm tra tính sẵn sàng của trục thời gian và đối soát biên — **KHÔNG** cắt rời các tệp `train.csv / val.csv / test.csv` và **KHÔNG** fit bộ tiền xử lý (`SimpleImputer`, `StandardScaler`, encoder) trước TASK 05.

## 1. Đối chiếu chênh lệch thứ tự giữa `T0` (`order_purchase_timestamp`) và `T1` (`order_approved_at`)

- Tổng số đơn model-eligible: **`94,472`**.
- Độ trễ duyệt (`T1 - T0`): Trung vị = **`0.3378 giờ`** (~20 phút, phổ biến với thẻ tín dụng); `P90` = **`33.3431 giờ`**; `P99` = **`85.3617 giờ`** (đặc trưng thanh toán `boleto`).
- Số đơn có độ trễ duyệt `> 24 giờ`: **`15,809` đơn**; `> 72 giờ`: **`1,770` đơn**.
- Tổng số đơn bị thay đổi thứ tự xếp hạng tương đối giữa `T0` và `T1`: **`93,833` đơn**.

## 2. So sánh hai trục sắp xếp cho bộ chia `70/15/15` (`66,130 / 14,171 / 14,171`)

| Chỉ số kiểm tra | Trục `order_purchase_timestamp` (`T0`, đã đăng ký) | Trục `order_approved_at` (`T1`, đề xuất kỹ thuật) |
|---|---:|---:|
| Kích thước Train / Val / Test | `66,130 / 14,171 / 14,171` | `66,130 / 14,171 / 14,171` |
| Mốc kết thúc Train | `2018-04-11 23:00:38` | `2018-04-12 15:35:24` |
| Mốc bắt đầu Validation | `2018-04-11 23:03:54` | `2018-04-12 15:35:25` |
| Mốc bắt đầu Test | `2018-06-18 21:53:19` | `2018-06-19 08:56:46` |
| Đơn Train có `T1 > Val.min(T1)` | **`96` đơn** | **`0` đơn** |
| Nhãn Train mở (`label_available_at > Val.min`) | `3,661` đơn | `3,476` đơn |
| Nhãn Val mở (`label_available_at > Test.min`) | `2,661` đơn | `2,611` đơn |
| Số đơn trùng timestamp biên Train/Val | `1` | `1` |
| Tỷ lệ Positive (Train / Val / Test) | `13.97%` / `10.85%` / `9.60%` | `13.97%` / `10.87%` / `9.58%` |

## 3. Khuyến nghị cho TASK 05

1. Trình người dùng phê duyệt giữ `order_purchase_timestamp` theo đặc tả V1.1–V1.5 hoặc chuyển trục sắp xếp chia tập sang `order_approved_at (T1)` để loại bỏ hoàn toàn `96` đơn chồng lấn `T1` giữa Train và Validation.
2. Ghi nhận `3,476` nhãn Train (theo trục `T1`) hoặc `3,661` nhãn Train (theo trục `T0`) có thời điểm phản hồi đánh giá rơi sau mốc bắt đầu Validation để kiểm chứng độ nhạy `label-embargo` ở TASK 05/09.
3. Thực hiện quy trình bất di bất dịch ở TASK 05: Chia tập theo thời gian TRƯỚC (`shuffle=False`) → chỉ `fit` Imputer/Scaler/Encoder trên tập `Train` → `transform` lên `Validation` và `Test`.
