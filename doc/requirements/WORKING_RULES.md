# QUY ĐỊNH LÀM VIỆC VÀ KIỂM SOÁT GIT (WORKING RULES)

Tài liệu này ghi nhận các quy tắc bắt buộc trong suốt vòng đời phát triển dự án **olist-delivery-delay-risk-analysis**.

## 1. Phạm vi không gian làm việc và bảo toàn tệp
- Chỉ làm việc trong thư mục dự án: `D:\olist-delivery-delay-risk-analysis`.
- Không truy cập, đọc trộm hoặc chỉnh sửa bất kỳ dự án nào khác ngoài phạm vi.
- Không tự ý xóa, ghi đè hoặc di chuyển các tệp có sẵn.
- Không tái sử dụng mã nguồn của các dự án cũ.
- Không tự mở rộng phạm vi ngoài bản đặc tả V1.1 đã được người dùng phê duyệt.

## 2. Tính trung thực khoa học và dữ liệu
- Không sử dụng dữ liệu giả (mock/synthetic data) để báo cáo chất lượng mô hình.
- Không tạo kết quả thực nghiệm giả và không hard-code metrics.
- Không thiết lập trước mô hình tốt nhất, hyperparameters tối ưu, threshold tối ưu hay tập đặc trưng cuối cùng.
- Không tự gán nhãn hoàn trả thực tế; tuân thủ định nghĩa target đại diện (`review_score <= 2`).
- Không suy diễn quan hệ nhân quả từ tương quan, Feature Importance hoặc giá trị SHAP khi chưa đủ bằng chứng thực nghiệm.

## 3. Ràng buộc công nghệ và kiến trúc
- Ngôn ngữ chính: Python; giao diện: Streamlit (4 trang chính, tiếng Việt).
- Không sử dụng dịch vụ trả phí.
- Không sử dụng Power BI.
- Không xây dựng hệ thống Frontend, Backend hoặc Database tách rời.
- Không tích hợp chatbot hoặc API LLM để sinh insight tự động.
- Không bắt buộc deploy online.
- Không cài đặt các framework Deep Learning (TensorFlow, PyTorch, CUDA) hoặc Docker nếu không có yêu cầu.

## 4. Quản lý môi trường Python
- Không tự nâng cấp hoặc hạ cấp phiên bản Python hệ thống.
- Không cài đặt thư viện trực tiếp vào môi trường Python global.
- Mọi thao tác cài đặt thư viện, chạy script và kiểm thử phải thực hiện qua môi trường ảo riêng `.venv/` tại thư mục gốc dự án.
- Mọi đường dẫn trong mã nguồn nghiệp vụ phải quản lý động bằng `pathlib`, không hard-code đường dẫn tuyệt đối của máy cá nhân.

## 5. Kiểm soát Git và quy trình chuyển Task
- Không tự động thực hiện `git commit`, `git push`, `git merge`, `git reset`, `git revert` hoặc tạo Git checkpoint khi chưa có chỉ thị trực tiếp từ người dùng.
- Không thay đổi cấu hình remote Git khi chưa được duyệt.
- Chỉ sử dụng các thao tác Git phục vụ kiểm tra trạng thái, nhánh, remote và lịch sử.
- Không xóa các tệp chỉ vì chúng được liệt kê trong `.gitignore`; không tự ý bật Git LFS khi chưa được duyệt.
- Quy trình làm việc chia thành 15 task tuần tự (`TASK 00` – `TASK 14`). Mỗi task phải có Acceptance Criteria, kết quả kiểm thử thực tế và bộ báo cáo lưu tại `doc/task_reports/TASK_XX/`.
- **Chỉ được chuyển sang task tiếp theo khi người dùng đã xem xét và phê duyệt.**
