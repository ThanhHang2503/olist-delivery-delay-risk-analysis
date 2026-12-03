# 07 — PHÂN BỐ XÁC SUẤT DỰ ĐOÁN & HIỆU CHUẨN (`CALIBRATION`)

## 1. Phân bố điểm xác suất (`baseline_probability_distribution.csv`)
- Cả `Effective Train` (`62,654` đơn) và `Effective Validation` (`11,560` đơn) chỉ có `Unique_Score_Count = 1`, `Min = Median = Mean = Max = 0.135745523031`, `Std_Score = 0.0`, `Zero_Variance_Confirmed = True`.

## 2. Bảng hiệu chuẩn trung thực (`baseline_calibration_metrics.csv`)
- Chỉ tồn tại **duy nhất `1` bin quan sát thực tế** chứa toàn bộ `11,560` đơn Validation (`Bin_Range = (0.1, 0.2]`, `Mean_Predicted_Prob = 0.135746`, `Observed_Positive_Fraction = 0.108997`, `Abs_Calibration_Gap = 0.026749`). Không bịa các bin rỗng còn lại trên Reliability Diagram (`F07`).
- Độ lệch `0.026749` (`+2.67` điểm phần trăm) phản ánh hiện tượng **dịch chuyển tỷ lệ dương theo thời gian (temporal class shift)** giữa `Effective Train` (`13.5746%`) và `Effective Validation` (`10.8997%`) sau `T_split_1`.
