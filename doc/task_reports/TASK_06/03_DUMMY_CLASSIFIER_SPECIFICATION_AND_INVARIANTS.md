# 03 — ĐẶC TẢ DUMMY CLASSIFIER & KIỂM CHỨNG TÍNH BẤT BIẾN (`DEC-031`)

## 1. Cấu hình chính thức
- Factory identifier: `dummy_prior` (alias hỗ trợ tương thích ngược `dummy_classifier` trong `pipeline_factory.py` và `model_registry.py`).
- Pipeline chính thức: `Pipeline([("preprocessor", DUMMY_PREPROCESSOR), ("classifier", DummyClassifier(strategy="prior", random_state=42))])`.
- Học duy nhất xác suất tiên nghiệm trên `Effective Train` (`62,654` đơn):
  - Lớp `0` (`review_score > 2`): `54,149` đơn → `class_prior_[0] = 0.864254476969`.
  - Lớp `1` (`review_score <= 2`, Positive): `8,505` đơn → `class_prior_[1] = 0.135745523031`.

## 2. Kiểm chứng bất biến giữa Feature Set A & Feature Set B (`baseline_feature_set_invariance.csv`)
- Fit đối chứng mô hình trên `Feature Set A` (`66` đặc trưng, `0.264s`) và `Feature Set B` (`93` đặc trưng): `Max_Abs_Prediction_Diff = 0.0`, `Exact_Array_Equal = True`, `Status = PASS`.
- Thử nghiệm nhiễu đặc trưng đầu vào (tăng `n_items` thêm `99` trong kiểm thử pytest): vector `predict_proba` giữ nguyên bất biến tuyệt đối.
- Do tính bất biến này, theo `DEC-031`, chỉ giữ **một baseline chung duy nhất** trong `model_comparison_registry.csv` (không nhân đôi thành hai dòng giống hệt gây nhiễu bảng so sánh).
