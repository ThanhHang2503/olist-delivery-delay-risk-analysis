# 00 — XÁC NHẬN PHÊ DUYỆT TASK 00 VÀ CẬP NHẬT ĐẶC TẢ V1.2

## 1. Xác nhận nghiệm thu TASK 00
- Người dùng đã chính thức nghiệm thu **TASK 00** và xác nhận **TASK PRE-00**.
- Trạng thái các task trong `doc/requirements/PROJECT_STATUS.csv` đã được cập nhật:
  - `TASK_PRE-00`: `PASS` (`APPROVED`).
  - `TASK_00`: `PASS` (`APPROVED`).
  - `TASK_01`: `IN_PROGRESS`.
  - `TASK_02` – `TASK_14`: `PENDING` (`NOT_STARTED`).

## 2. Thay đổi yêu cầu Visibility sang Public (V1.2)
- Theo chỉ thị phê duyệt của người dùng tại TASK 01.0, yêu cầu hiển thị của repository `ThanhHang2503/olist-delivery-delay-risk-analysis` được điều chỉnh từ `Private` sang **`Public`**.
- **Không** coi trạng thái `Public` của repository là lỗi hay cảnh báo.
- Đã ban hành tài liệu đặc tả mới [PROJECT_REQUIREMENTS_V1.2.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.2.md), giữ nguyên toàn bộ 18 nhóm yêu cầu và 10 mục A–J của bản V1.1, chỉ cập nhật nội dung Visibility thành `Public`.
- **Bảo toàn lịch sử:** Không xóa hoặc ghi đè `PROJECT_REQUIREMENTS_V1.1.md` và toàn bộ báo cáo tại `doc/task_reports/TASK_00/`.

## 3. Danh sách tài liệu đã cập nhật ở TASK 01.0
- Tạo mới: `doc/requirements/PROJECT_REQUIREMENTS_V1.2.md`.
- Cập nhật: `configs/project_config.yaml` (`version: "1.2"`, `status: "TASK_01_IN_PROGRESS"`, `repository.visibility: "Public"`).
- Cập nhật: `doc/requirements/PROJECT_STATUS.csv`.
- Cập nhật: `doc/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.csv` (`REQ-001` chuyển sang `PASS`, `REQ-004` chuyển sang `IN_PROGRESS`).
- Cập nhật: `doc/logs/DECISION_LOG.md` (phê duyệt `DEC-001`, `DEC-003`; bổ sung `DEC-005`).

## 4. Trạng thái môi trường Python
- Giữ nguyên môi trường ảo `.venv/` sử dụng `Python 3.12.0rc3` đã thiết lập và xác minh tại TASK 00 (`DEC-001`).
- Không nâng cấp, hạ cấp hoặc chỉnh sửa Python global.
- Các thiết lập phần cứng khuyến nghị tiếp tục giữ nguyên: thiết bị CPU, `n_jobs=4`, `random_seed=42`.
