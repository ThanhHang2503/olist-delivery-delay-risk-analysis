# 03 — EXPANDED POINT-IN-TIME VALIDATION REPORT (`27` HISTORICAL FEATURES — TASK 05.3 / `W26`)

Xem kết quả đầy đủ tại [expanded_truncation_test_results.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/expanded_truncation_test_results.csv), [expanded_future_perturbation_test_results.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/expanded_future_perturbation_test_results.csv), [pit_edge_case_tests.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/pit_edge_case_tests.csv) và mã nguồn [expanded_pit_validation.py](file:///D:/olist-delivery-delay-risk-analysis/src/feature_engineering/expanded_pit_validation.py).

## 1. Mở rộng Truncation Test lên toàn bộ `27` đặc trưng lịch sử (`16 Seller + 11 Route`)

Đối chiếu song song toàn bộ `27` cột (bao gồm toàn bộ `count`, `rate`, `mean_delay_days`, `mean_delivery_hours`, `multi-seller min/max/mean/ratio/cold_start_count`, `30d/90d rolling counts` và `flags`), kiểm tra cả **giá trị số, `NaN missing mask` và `dtype`**:

| Mốc cắt (`Cutoff_Timestamp`) | Số đơn kiểm tra | Số cột lịch sử | `Max_Abs_Diff` | Sai lệch Missing Mask | Sai lệch Dtype | Kết quả |
|---|---:|---:|---:|---:|---:|---|
| `2017-09-01` | `21,960` | `27` | `0.0` | `0` | `0` | **`PASS`** |
| `2018-02-01` | `50,144` | `27` | `0.0` | `0` | `0` | **`PASS`** |
| `2018-05-01` | `69,832` | `27` | `0.0` | `0` | `0` | **`PASS`** |

## 2. Mở rộng Future Perturbation Test (`cutoff = 2018-02-01`, `50,144` đơn trước cutoff)

| Kịch bản đột biến bản sao bộ nhớ | Số dòng tác động | Số cột kiểm chứng | `Max_Abs_Diff` | Sai lệch Mask/Dtype | Kết quả |
|---|---:|---:|---:|---:|---|
| `Mutate_Future_Approvals_Deliveries_Reviews` | `49,632` | `27` | `0.0` | `0` / `0` | **`PASS`** |
| `Add_Synthetic_Future_Events` | `+500` đơn tương lai | `27` | `0.0` | `0` / `0` | **`PASS`** |
| `Remove_And_Flip_Post_Cutoff_Deliveries` | `49,731` | `27` | `0.0` | `0` / `0` | **`PASS`** |
| `Shuffle_Input_Row_Order` | `99,441` (đảo thứ tự toàn bảng) | `27` | `0.0` | `0` / `0` | **`PASS`** |

## 3. Kiểm thử biên & trường hợp đặc biệt (`pit_edge_case_tests.csv`)

Cả **`7/7`** kiểm thử biên trên cấu trúc sự kiện tổng hợp đều đạt **`PASS`**:
1. `Same_Timestamp_Delivery_Tie`: Sự kiện giao `== T1` bị loại nghiêm ngặt bởi toán tử `<` (`cnt = 0`).
2. `Thin_History_Exactly_4_Deliveries`: Đúng `4` đơn giao trước `T1` → `seller_low_history_sample_flag = 1`.
3. `Sufficient_History_Exactly_5_Deliveries`: Đúng `5` đơn giao trước `T1` → `seller_low_history_sample_flag = 0`.
4. `Approved_Before_Cutoff_Delivered_After`: Đơn duyệt trước cutoff nhưng giao sau cutoff được tính vào `approved_count` (`5`) và **không** lọt vào `completed_delivery_count` (`4`).
5. `Self_Exclusion_Current_Order_ID`: Đơn hiện tại không tự tính vào lịch sử chính nó (`cnt = 4`).
6. `New_Seller_And_New_Route_Cold_Start`: Seller mới và route mới giữ `cold_start_flag = 1`, `rate = None`.
7. `Rolling_30d_Window_Boundary`: Cửa sổ `30d` tách chính xác sự kiện ngoài `30` ngày (`30d = 3`).
