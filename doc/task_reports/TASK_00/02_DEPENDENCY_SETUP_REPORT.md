# 02 — BÁO CÁO THIẾT LẬP MÔI TRƯỜNG PYTHON VÀ THƯ VIỆN

## 1. Môi trường ảo `.venv`

- **Python nguồn sử dụng:** `Python 3.12.0rc3` (`C:\Users\PC\AppData\Local\Programs\Python\Python312\python.exe`).
- **Đường dẫn môi trường ảo:** `D:\olist-delivery-delay-risk-analysis\.venv\`.
- **Interpreter thực thi:** `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe`.
- **Quyết định kỹ thuật:** Không nâng cấp/hạ cấp Python hệ thống và không cài đặt bất kỳ gói nào vào môi trường global; cô lập hoàn toàn trong `.venv\`. Không cài đặt TensorFlow, PyTorch, CUDA hoặc Docker trong `.venv\`.

## 2. Danh sách 19 thư viện cốt lõi đã cài đặt (ghim tại `requirements.txt`)

| Nhóm | Thư viện | Phiên bản thực tế | Kết quả import |
|---|---|---:|---|
| Xử lý dữ liệu | `pandas` | `3.1.2` | PASS |
| Xử lý dữ liệu | `numpy` | `2.5.5` | PASS |
| Xử lý dữ liệu | `scipy` | `1.18.1` | PASS |
| Machine Learning | `scikit-learn` | `1.9.1` | PASS |
| Machine Learning | `lightgbm` | `4.7.0` | PASS |
| Machine Learning | `joblib` | `1.6.0` | PASS |
| Trực quan hóa | `matplotlib` | `3.11.2` | PASS |
| Trực quan hóa | `seaborn` | `0.13.2` | PASS |
| Trực quan hóa | `plotly` | `7.2.0` | PASS |
| Explainable AI | `shap` | `0.54.1` | PASS |
| Giao diện | `streamlit` | `1.68.0` | PASS |
| Notebook | `jupyter` | `1.1.1` | PASS |
| Notebook | `ipykernel` | `7.4.0` | PASS |
| Cấu hình & Dữ liệu | `pyyaml` | `6.0.4` | PASS |
| Cấu hình & Dữ liệu | `pyarrow` | `26.0.1` | PASS |
| Cấu hình & Dữ liệu | `openpyxl` | `3.1.5` | PASS |
| Kiểm thử | `pytest` | `9.2.0` | PASS |
| Công cụ hỗ trợ | `psutil` | `7.2.2` | PASS |
| Công cụ hỗ trợ | `tqdm` | `4.70.1` | PASS |

Ngoài ra, toàn bộ cây phụ thuộc đầy đủ được khóa lại trong `requirements-lock.txt` (`pip freeze`).

## 3. Kiểm tra tương thích và xung đột (`pip check`)

- **Lệnh:** `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe -m pip check`
- **Kết quả:** `No broken requirements found.` (0 xung đột dependency).
- **Thông báo phụ (không ảnh hưởng chức năng):** `pip` trong `.venv` là phiên bản `23.2.1` (có thông báo phiên bản mới `26.3`, giữ nguyên ổn định không cần nâng cấp bắt buộc).
- **Kiểm tra import tự động:** Toàn bộ 19/19 thư viện đều import thành công qua cả `main.py` và `pytest` (`test_dependency_imports`).
- **Ghi chú phiên bản:** Hệ sinh thái cài đặt sử dụng `pandas 3.1.2`, `numpy 2.5.5`, `scikit-learn 1.9.1`, `lightgbm 4.7.0`, `shap 0.54.1`, `streamlit 1.68.0` đều tương thích với nhau trên `Python 3.12.0rc3` tại thời điểm kiểm tra import và `pip check`.
