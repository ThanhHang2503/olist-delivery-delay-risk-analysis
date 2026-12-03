# 21 — REPRODUCIBILITY & PERFORMANCE REPORT (TASK 04.21)

Xem log kiểm chứng chi tiết tại [fe_reproducibility_check.json](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/fe_reproducibility_check.json) và tóm tắt phiên chạy tại [fe_run_summary.json](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/fe_run_summary.json).

## 1. Kiến trúc hiệu năng (`Vectorized O(N log N) Point-in-Time Engine`)

- Thay vì duyệt từng dòng $O(N^2)$ (rất chậm trên `94,472` đơn × `100k+` sự kiện), module [point_in_time.py](file:///D:/olist-delivery-delay-risk-analysis/src/feature_engineering/point_in_time.py) sắp xếp các bảng sự kiện theo `(Entity_ID, Available_At)` kết hợp **tìm kiếm nhị phân (`np.searchsorted(..., side="left")`)** và **tổng tiền tố (`cumsum`)** theo từng thực thể để đảm bảo chính xác toán tử `Source_Event_Available_At < T1`.
- Thời gian thực thi toàn bộ 8 bước của `src.feature_engineering.run_feature_engineering` trên CPU (gồm đối soát SHA-256 raw/interim, target, 66 base features, PIT Seller & Route, kiểm toán leakage, Truncation Test ở 3 mốc, Future Perturbation Test trên `48,677` dòng, sinh contract và 4 biểu đồ 300 DPI):
  - **Lần chạy 1 (`Run 1`):** **`68.414 giây`**, đỉnh bộ nhớ RAM (`tracemalloc`): **`575.30 MB`**.
  - **Lần chạy 2 (`Run 2`):** **`69.017 giây`**, đỉnh bộ nhớ RAM (`tracemalloc`): **`573.85 MB`**.

## 2. Kiểm chứng tái lập hai lần (Two-Run Bitwise SHA-256 Verification)

- **Số tệp đầu ra trọng yếu được đối chiếu SHA-256 giữa Run 1 và Run 2 (`data/processed/`, `artifacts/tables/feature_engineering/`, `data/metadata/`):** **`47` tệp**.
- **Số tệp khớp SHA-256 tuyệt đối 100% (`identical_sha256_count`):** **`47 / 47`** (`diff_files = []`).
- **Tính toàn vẹn dữ liệu đầu vào bất biến:**
  - `raw_ok = true` (`9/9` tệp CSV gốc tại `data/raw_data/` khớp SHA-256 với `raw_manifest.json`).
  - `interim_ok = true` (`12/12` tệp dữ liệu sạch tại `data/interim/` khớp SHA-256 với `interim_manifest.json`).
- **Hạt giống ngẫu nhiên:** Cố định `random_seed = 42` trong `configs/feature_config.yaml` và toàn bộ cấu hình liên quan.
