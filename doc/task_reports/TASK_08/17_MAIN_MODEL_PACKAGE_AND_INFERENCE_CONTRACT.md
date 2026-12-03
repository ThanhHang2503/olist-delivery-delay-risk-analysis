# 17_MAIN_MODEL_PACKAGE_AND_INFERENCE_CONTRACT — ĐÓNG GÓI MAIN MODEL VÀ HỢP ĐỒNG SUY LUẬN

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Danh sách 14+ tệp trong `models/main_model/`

| File_Name | Relative_Path | Size_Bytes | SHA256 |
| --- | --- | --- | --- |
| classifier.joblib | models/main_model/classifier.joblib | 21695609 | bb63df1c819b3050a2d372bb88c94d305a72316ca58edd81722b8eb9ccca87ab |
| dependency_versions.json | models/main_model/dependency_versions.json | 146 | 66769473a57d2ee632c352b30510c524a013f19be8d1159453f1e0adf6f78548 |
| feature_schema.json | models/main_model/feature_schema.json | 1982 | 1aee02907855f81e04bacc47e96036d8f4642efe375c04e79b3bd764fa5fc6dd |
| inference_contract.json | models/main_model/inference_contract.json | 2330 | 14e016413be33e2e4cb211bb55fd7ed11bcd5d39bdb8f399caba4f7d530bae25 |
| main_model.joblib | models/main_model/main_model.joblib | 21739115 | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c |
| main_model_lock.json | models/main_model/main_model_lock.json | 1494 | 1985b910d27c080ee6b7a655c8d4f58eeb25a38d932639e2dfa4de8a40fa1637 |
| MODEL_CARD.md | models/main_model/MODEL_CARD.md | 692 | aee54e47a0cff97dab8e6a56334dfe5b9925555c2c27a70b6581c3828b64c027 |
| model_config.yaml | models/main_model/model_config.yaml | 392 | 176fba52601955e855ae8071c1e46cb611f4612ddbb949ca3855283a9c08f020 |
| model_metadata.json | models/main_model/model_metadata.json | 2041 | e5e3e73bb8e1566df73c25f91dc2738103727edd8faf7dec92d57bb1dd0a466d |
| preprocessor.joblib | models/main_model/preprocessor.joblib | 15227 | 933d376800d0dba48aa0d44bf384a10fb35bdbffe463d064e6d50b533c730cb1 |
| README.md | models/main_model/README.md | 540 | ff7713cb795786282fb57f1626cb6bfe398ef2ff63a343b926df39c993cc852f |
| threshold_config.json | models/main_model/threshold_config.json | 405 | 3a9d294bc6a5fbceebf92d5304ed2add0b4d28a630120aa307d97441ea2b7c70 |
| transformed_feature_names.csv | models/main_model/transformed_feature_names.csv | 19032 | 50a074a179d627fdab15ae083d08684f4556275cccfceb6ff40305039478e8ad |

- Pipeline sử dụng `PredictionService` & `load_main_model_package` độc lập tại `src/inference/` (chỉ cần `Feature Set A`, 66 đặc trưng, không cần historical store).
