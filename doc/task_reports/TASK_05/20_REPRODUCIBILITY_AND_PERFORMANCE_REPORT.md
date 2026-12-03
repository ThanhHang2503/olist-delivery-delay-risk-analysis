# 20 — REPRODUCIBILITY & PERFORMANCE REPORT (TASK 05.29 / `W28`)

Xem chi tiết log tái lập hai lần tại [experimental_setup_repro_summary.json](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/experimental_setup_repro_summary.json), [experimental_setup_reproducibility.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/experimental_setup_reproducibility.csv), thời gian từng bước tại [pipeline_runtime.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/pipeline_runtime.csv), và RAM tại [memory_usage_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/memory_usage_profile.csv), [sparse_dense_comparison.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/sparse_dense_comparison.csv).

## 1. Kiểm chứng tái lập hai lần (`Run 1` vs `Run 2` — Bitwise & Logical Verification)

- **Tệp dữ liệu/bảng/hợp đồng xác định (`CSV`, `Parquet`, `YAML`, `JSON`):** **`65 / 65` tệp khớp SHA-256 100%** (`deterministic_diff_files = []`).
- **Tệp serialization `.joblib` (`PREPROCESSOR_ONLY`):** **`4 / 4` tệp khớp SHA-256 100%** (`linear_preprocessor.joblib` & `tree_preprocessor.joblib` cho Set A & Set B), đồng thời kiểm chứng chéo tham số logic bên trong:
  - `logical_preprocessor_medians_match = true`
  - `logical_preprocessor_scales_match = true`
  - `logical_ohe_categories_match = true`
- **Split & CV Order-ID Hashes:** `split_hashes_match = true` (`Train Nominal/Effective`, `Val Nominal/Effective`, `Test`, `Refit`), `cv_hashes_match = true` (`5/5` folds Train & Val).

## 2. Runtime & Đo `Peak RSS` thực tế qua `psutil` (`W28`)

- **Phạm vi đo:** Tiến trình Python đơn luồng (`psutil.Process().memory_info().rss`), phân tách rạch ròi với `tracemalloc` (chỉ đo cấp phát Python heap, không phải tổng RAM tiến trình).
  - **Lần chạy 1 (`Run 1`):** Tổng runtime = **`573.9113 giây`** | **`Peak RSS = 1,029.86 MB`** | `tracemalloc peak = 610.61 MB`.
  - **Lần chạy 2 (`Run 2`):** Tổng runtime = **`524.5464 giây`** (`Step 3 Expanded 27-Feature PIT`: `331.89s`; `Step 6 Parity`: `70.57s`; `Step 7 Preprocessing`: `22.05s`; `Step 5 CV`: `17.37s`; `Step 4 Split`: `13.85s`) | **`Peak RSS = 1,002.70 MB`** | `tracemalloc peak = 609.30 MB`.
- **Hồ sơ ma trận biến đổi (`Effective Train`, `62,654` dòng):**
  - `Feature Set A` (`66 → 563` cột): `3,524,150` non-zeros, mật độ `0.0999` (`9.99%`), CSR sparse **`40.57 MB`** vs dense ước tính `269.12 MB`.
  - `Feature Set B` (`93 → 590` cột): `4,766,668` non-zeros, mật độ `0.1289` (`12.89%`), CSR sparse **`54.79 MB`** vs dense ước tính `282.03 MB`.
