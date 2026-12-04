# ĐỀ XUẤT NGHIÊN CỨU MỞ RỘNG (FUTURE WORK)

1. **Multi-Stage Risk Monitoring (T1 → Handoff → In-Transit → Delivered):** Cập nhật điểm rủi ro động khi phát sinh sự kiện bàn giao vận chuyển và trễ hạn trung chuyển sau `T1` nhằm giảm tác động trần thông tin của điểm cắt `T1`.
2. **Probability Calibration trên tập Holdout độc lập mới:** Do mô hình Random Forest chưa hiệu chuẩn có mức dự đoán trung bình (`0.1235`) cao hơn tỷ lệ thực tế trên Test (`0.0958`), nghiên cứu triển khai tương lai có thể đánh giá isotonic/Platt calibration trên cửa sổ mới.
3. **A/B Testing can thiệp CSKH:** Kiểm chứng thực nghiệm xem việc liên hệ chủ động với nhóm `alert = 1` có thực sự cải thiện tỷ lệ `review_score <= 2` hay không (tránh suy diễn nhân quả từ SHAP hoặc EDA).
4. **Dữ liệu hoàn trả thực tế & năng lực vận chuyển:** Thu thập nhãn trả hàng/hoàn tiền vật lý và dữ liệu năng lực kho/carrier theo ngày để thay thế biến đại diện `review_score <= 2`.
