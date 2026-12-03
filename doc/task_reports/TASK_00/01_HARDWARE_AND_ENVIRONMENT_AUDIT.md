# 01 — KIỂM TRA CẤU HÌNH MÁY VÀ MÔI TRƯỜNG

## 1. Phần cứng hệ thống

| Thành phần | Thông số thực tế đo được |
|---|---|
| CPU | `11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz` (`2419 MHz`, kiến trúc `Intel64 Family 6 Model 140 Stepping 1`) |
| Số nhân vật lý / luồng logic | **4 nhân vật lý / 8 luồng logic** (`psutil.cpu_count(logical=False) == 4`, `logical=True == 8`) |
| Kiến trúc hệ thống | `AMD64` (64-bit) |
| Tổng dung lượng RAM | **23.69 GB** |
| RAM khả dụng tại thời điểm kiểm tra | **11.58 GB – 12.18 GB** |
| Tổng dung lượng ổ D | **204.69 GB** (đã sử dụng: `38.17 GB`) |
| Dung lượng trống ổ D | **166.51 GB** |
| GPU | `Intel(R) Iris(R) Xe Graphics` (GPU tích hợp; không có GPU rời NVIDIA/CUDA) |

## 2. Phần mềm và công cụ phát triển

| Công cụ | Trạng thái & Phiên bản thực tế |
|---|---|
| Hệ điều hành | `Windows-11-10.0.26200-SP0` (`DisplayVersion: 25H2`, `CurrentBuild: 26200`) |
| Python hệ thống | `Python 3.12.0rc3` (`C:\Users\PC\AppData\Local\Programs\Python\Python312\python.exe`) |
| Python Launcher (`py`) | Có thư mục `Launcher` trong `Programs\Python`, nhưng `py -0p` báo `No installed Pythons found!` |
| `pip` hệ thống | `pip 23.2.1` |
| Thư mục `Python311` | Chỉ còn thư mục `Doc\`, không có `python.exe` |
| Git | `git version 2.56.1.windows.2` (qua WinGet `Git.MinGit`, chưa thêm vào `PATH` mặc định) |
| GitHub CLI (`gh`) | **Chưa cài đặt** |
| Jupyter (global) | **Chưa cài đặt ở global** (đã cài riêng vào `.venv/` của project) |
| Khả năng tạo Virtual Environment | **Hoạt động** — đã tạo thành công `.venv/` bằng `python -m venv` |

## 3. Lưu ý về môi trường global (chỉ ghi nhận, không thay đổi)

- Python global `3.12.0rc3` có sẵn nhiều gói bên ngoài phạm vi đồ án (bao gồm `tensorflow`, `torch`, `keras`, `fastapi`, v.v.).
- Tuân thủ quy định dự án, **không** dùng môi trường global và **không** nâng/hạ cấp Python global; toàn bộ đồ án cô lập trong `.venv/`.

## 4. Đánh giá khả năng chạy các công nghệ của đồ án trên CPU

| Thư viện / Mô hình | Khả năng chạy trên cấu hình thực tế | Ghi chú kỹ thuật |
|---|---|---|
| Pandas, NumPy, SciPy | **Rất tốt** | Bộ Olist (~100k đơn hàng) chiếm vài chục đến vài trăm MB RAM; hoàn toàn vừa vặn trong 11.5+ GB RAM trống. |
| Scikit-learn (Dummy, Logistic Regression, Decision Tree, Random Forest) | **Tốt** | Khuyến nghị giới hạn `n_jobs=4` (tương ứng số nhân vật lý) để tránh chiếm toàn bộ 8 luồng gây chậm hệ thống. |
| LightGBM | **Rất tốt** | Tối ưu cho dữ liệu bảng trên CPU đa nhân (`n_jobs=4`), tốc độ huấn luyện nhanh. |
| SHAP | **Tốt (cần quản lý kích thước mẫu nền/tính toán)** | Với `TreeExplainer` (LightGBM/Decision Tree/Random Forest) tốc độ nhanh; với tập kiểm thử lớn hoặc `KernelExplainer`/`LinearExplainer`, nên tính theo batch hoặc giới hạn kích thước nền hợp lý để tránh nghẽn RAM/CPU. |
| Streamlit & Plotly | **Tốt** | Chạy mượt ở localhost; nên dùng `@st.cache_data` và `@st.cache_resource` ở `TASK 11` để tránh tính lại khi đổi bộ lọc. |

## 5. Đề xuất cấu hình thực nghiệm phù hợp

- **Thiết bị chạy:** `CPU` (`device_preference: cpu`), không yêu cầu GPU/CUDA.
- **Mức độ song song khuyến nghị:** `n_jobs = 4` (đã ghi nhận tại `configs/experiment_config.yaml`).
- **Quản lý bộ nhớ:** Lưu dữ liệu trung gian/đã xử lý bằng định dạng `parquet` hoặc CSV nén hợp lý, tránh giữ nhiều bản sao DataFrame lớn đồng thời trong RAM.
