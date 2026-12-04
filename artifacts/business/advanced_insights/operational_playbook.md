# OPERATIONAL PLAYBOOK ĐỀ XUẤT (KHÔNG PHẢI QUY TRÌNH ĐÃ TRIỂN KHAI TẠI OLIST)

> Lưu ý quan trọng: Playbook này được thiết kế từ bằng chứng thực nghiệm lịch sử Olist (2016–2018) và Explainability trên Main Model (`random_forest_a_after_tuning`). Đây là đề xuất vận hành định hướng kiểm chứng, không mô tả quy trình Olist đang vận hành thực tế và không dùng mô hình để tự động từ chối đơn hay xử phạt người bán.

## 1. Quy trình xử lý Binary Alert tại T1 (`DEC-047`)
- **Khi `alert = 1` (`probability_score >= 0.15476736`):** CSKH ưu tiên rà soát theo thứ tự xác suất thô và 3 đặc trưng đóng góp dương hàng đầu từ TreeSHAP (ví dụ đơn đa người bán, tuyến xa, cước cao), chủ động kiểm tra trạng thái xác nhận từ seller.
- **Khi `alert = 0` (`probability_score < 0.15476736`):** Đơn tiếp tục đi qua luồng giám sát vận hành chuẩn. Không được hiểu là "đơn chắc chắn an toàn" vì `984` đơn FN trên Test vẫn phát sinh review thấp (trong đó `21.75%` có giao trễ sau `T1`).

## 2. Xếp hạng theo Capacity & Chi phí giả định
- Kết quả Top-K (`1%`–`30%`) từ `TASK 09` là mô phỏng hồi cứu thứ tự điểm số trên Test (`Top 1% = 142 đơn`, phát hiện `63` đơn positive, `Precision@K = 44.37%`). Trong vận hành thực tế cần kiểm chứng thêm bằng thí nghiệm có đối chứng.
- Khoảng ưu thế chi phí giả định `4.6096 < Cost_FN / Cost_FP < 11.2693` chỉ phản ánh mô phỏng tuyến tính đơn vị tương đối (`DEC-045`), không đại diện cho lợi nhuận hay chi phí tiền tệ thật.
