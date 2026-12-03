# 00 — TIẾP NHẬN NGHIỆM THU TASK 06 & CÁC QUYẾT ĐỊNH `DEC-034–DEC-037`, `W36–W42`

- **Ngày thực hiện:** `2026-12-03`
- **Trạng thái phê duyệt:**
  - `TASK PRE-00` – `TASK 06`: `PASS — APPROVED`
  - `TASK 07`: `IN_PROGRESS` (`TASK 08–14`: `PENDING`)
- **Các quyết định kỹ thuật khóa cho TASK 07:**
  - `DEC-034`: Huấn luyện đủ `8` cặp `Model × Feature Set` (`Logistic Regression`, `Decision Tree`, `Random Forest`, `LightGBM` × Set `A`/`B`).
  - `DEC-035`: Ngân sách tuning `16/24/24/24` cấu hình mỗi bộ (`88` cấu hình/bộ, `440` CV fits/bộ + `4` final fits = `444` fits/bộ; tổng hai bộ `888` fits).
  - `DEC-036`: Khảo sát cả không weighting và class weighting ngay trong ngân sách `16/24/24/24` (không nhân đôi ngân sách, không SMOTE/resampling).
  - `DEC-037`: Giữ đầy đủ before/after tuning, 5-fold Expanding CV, `AP` chính, threshold `0.50` & max `F1+` trên Effective Validation, Final Refit Option A (`62,654`), Test Lock (`14,171`).
- **Yêu cầu bổ sung `W36–W42`:** Kiểm tra strict `<` label availability (`W36`), threshold optimizer brute-force parity (`W37`), fold-paired `Delta AP` (`W38`), đính chính cách diễn giải baseline (`W39`), minh chứng pytest/Git thực tế (`W40`), PR curve (`W41`) và Single Source of Truth (`W42`).
- **Tài liệu đặc tả:** [PROJECT_REQUIREMENTS_V1.8.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.8.md), [training_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/training_config.yaml), [tuning_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/tuning_config.yaml).
