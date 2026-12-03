# 06 — KẾT QUẢ KIỂM THỬ NỀN TẢNG (TASK 00.9)

## 1. Các lệnh kiểm thử đã chạy trong `.venv`

1. `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe -m pip check`
2. `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe main.py`
3. `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe -m pytest -v D:\olist-delivery-delay-risk-analysis\tests`
4. `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\jupyter.exe --version`
5. Kiểm tra Git & GitHub API (chỉ đọc): `git.exe status`, `git.exe remote -v`, `git.exe branch -a`, `git.exe log -n 5 --oneline`, `Invoke-RestMethod https://api.github.com/repos/ThanhHang2503/olist-delivery-delay-risk-analysis`.

## 2. Kết quả chi tiết 24 hạng mục kiểm tra (TASK 00.9)

| # | Hạng mục kiểm tra | Trạng thái | Minh chứng / Ghi chú |
|---:|---|---|---|
| 1 | Project root đúng đường dẫn `D:\olist-delivery-delay-risk-analysis` | PASS | `test_project_root_and_path_resolution` & `main.py` |
| 2 | Không có tệp ngoài phạm vi bị chỉnh sửa | PASS | Chỉ làm việc trong `D:\olist-delivery-delay-risk-analysis` |
| 3 | Các thư mục cần thiết đã được tạo | PASS | 37 thư mục con chuẩn; `test_required_project_structure` PASS |
| 4 | Virtual environment `.venv` hoạt động | PASS | `In VirtualEnv: True (matches .venv: True)` |
| 5 | Python sử dụng đúng interpreter trong `.venv` | PASS | `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe` |
| 6 | Dependencies đã được cài đặt | PASS | 19 thư viện cốt lõi + dependencies trong `.venv` |
| 7 | Import thư viện thành công | PASS | `19/19` bài test `test_dependency_imports` PASSED |
| 8 | `pip check` không có xung đột | PASS | `No broken requirements found.` |
| 9 | Config YAML đọc được | PASS | `Configs Loaded: project, experiment, model` |
| 10 | Tỷ lệ Train/Validation/Test có tổng bằng 1 | PASS | `0.70 + 0.15 + 0.15 = 1.0` (`test_config_validation` PASS) |
| 11 | Temporal Split được cấu hình đúng | PASS | `method: temporal`, `time_column: order_purchase_timestamp`, `shuffle: false`, `seed: 42` |
| 12 | Danh sách Baseline và 4 mô hình đúng | PASS | `dummy_classifier` + `logistic_regression`, `decision_tree`, `random_forest`, `lightgbm`; `selected_main_model: null` |
| 13 | Streamlit cấu hình đúng phạm vi 4 trang | PASS | `framework: streamlit`, `language: Vietnamese`, `num_main_pages: 4`, 7 dashboard tabs |
| 14 | `README.md` phản ánh đúng hiện trạng | PASS | Ghi rõ các hạng mục TASK 00 đã xong và các task sau là `Pending` |
| 15 | `requirements.txt` có phiên bản thư viện | PASS | Ghim `==` toàn bộ 19 thư viện (+ `requirements-lock.txt`) |
| 16 | `.gitignore` phù hợp | PASS | Loại trừ `.venv/`, `__pycache__/`, `.pytest_cache/`, `.ipynb_checkpoints/`, `.env`, secrets, dữ liệu/model/video lớn |
| 17 | `main.py` chạy thành công | PASS | Exit code `0`, `Status: FOUNDATION READY (TASK 00)` |
| 18 | `pytest` chạy thành công | PASS | `23 passed in 24.30s` |
| 19 | Tài liệu yêu cầu đầy đủ | PASS | Đủ 5 tệp trong `doc/requirements/` và 3 nhật ký trong `doc/logs/` |
| 20 | Ma trận yêu cầu truy vết đầy đủ | PASS | `REQUIREMENTS_TRACEABILITY_MATRIX.csv` phủ đủ `REQ-001`..`REQ-018` |
| 21 | Không có metrics hoặc mô hình giả | PASS | `models/` và `artifacts/` giữ rỗng; placeholder trong YAML là `null` |
| 22 | Không có commit hoặc push mới | PASS | `git status` báo `No commits yet`; chỉ chạy lệnh đọc |
| 23 | Không có secret được ghi vào project | PASS | Không ghi token, mật khẩu hay `.env` |
| 24 | Các task tiếp theo chưa được triển khai | PASS | `TASK_01`..`TASK_14` ở trạng thái `PENDING` |

**Lưu ý ngoài checklist kỹ thuật local:** Kiểm tra GitHub API phát hiện repository `ThanhHang2503/olist-delivery-delay-risk-analysis` hiện đang ở chế độ `public` (`private: False`), không khớp yêu cầu `Private`. Nội dung này được ghi nhận làm cảnh báo tại `00_PRE00_AND_REPOSITORY_CHECK.md` và `08_TASK_00_FINAL_REPORT.md`.
