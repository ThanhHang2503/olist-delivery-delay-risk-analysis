# 08_BUSINESS_COST_AND_BREAK_EVEN_REPORT — PHÂN TÍCH CHI PHÍ TƯƠNG ĐỐI GIẢ ĐỊNH & HÒA VỐN (`DEC-045`)

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Phân tích điểm hòa vốn (Break-Even Ratio `Cost_FN / Cost_FP`)

| Comparison | Inequality | Break_Even_Ratio_r | Advantage_Interval | Main_Model_FP | Main_Model_FN | Reference_Cost_At_BreakEven |
| --- | --- | --- | --- | --- | --- | --- |
| Main_Model_Locked vs No_Alert | 1724 + 984*r < 1358*r | 4.609626 | r > 4.6096 | 1724 | 984 | 6259.871658 |
| Main_Model_Locked vs All_Alert | 1724 + 984*r < 12813 | 11.269309 | r < 11.2693 | 1724 | 984 | 12813.000000 |
| Main_Model_Strict_Dominance_Range | Beats BOTH No_Alert and All_Alert | NaN | 4.6096 < Cost_FN/Cost_FP < 11.2693 | 1724 | 984 | NaN |

## So sánh tổng chi phí giả định across 6 kịch bản

| Scenario_ID | Scenario_Name | Registration_Status | Cost_Ratio_FN_Over_FP | Policy_ID | Policy_Label | Policy_Type | FP | FN | Alert_Rate | Total_Relative_Cost | Cost_Per_Order | Relative_Cost_Reduction_vs_No_Alert | Relative_Cost_Reduction_vs_All_Alert |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| COST_1_1 | Equal cost | POST_HOC_EXPLORATORY | 1.000000 | A_NO_ALERT | No-Alert (All Negative) | BASELINE_EXTREME | 0 | 1358 | 0.000000 | 1358.000000 | 0.095830 | 0.000000 | 0.894014 |
| COST_1_1 | Equal cost | POST_HOC_EXPLORATORY | 1.000000 | B_RF_REF_050 | Main Model @ 0.50 | REFERENCE_THRESHOLD | 0 | 1358 | 0.000000 | 1358.000000 | 0.095830 | 0.000000 | 0.894014 |
| COST_1_1 | Equal cost | POST_HOC_EXPLORATORY | 1.000000 | C_RF_LOCKED_OPT | Main Model @ Locked (0.1548) | OFFICIAL_LOCKED_POLICY | 1724 | 984 | 0.148049 | 2708.000000 | 0.191094 | -0.994109 | 0.788652 |
| COST_1_1 | Equal cost | POST_HOC_EXPLORATORY | 1.000000 | D_ALL_ALERT | All-Alert (All Positive) | BASELINE_EXTREME | 12813 | 0 | 1.000000 | 12813.000000 | 0.904170 | -8.435199 | 0.000000 |
| COST_1_1 | Equal cost | POST_HOC_EXPLORATORY | 1.000000 | E_TOP_15PCT_CAP | Exploratory Top 15% Capacity | POST_HOC_EXPLORATORY | 1750 | 982 | 0.150000 | 2732.000000 | 0.192788 | -1.011782 | 0.786779 |
| COST_1_2 | Mild FN priority | PRE_REGISTERED_DESCRIPTIVE | 2.000000 | A_NO_ALERT | No-Alert (All Negative) | BASELINE_EXTREME | 0 | 1358 | 0.000000 | 2716.000000 | 0.191659 | 0.000000 | 0.788028 |
| COST_1_2 | Mild FN priority | PRE_REGISTERED_DESCRIPTIVE | 2.000000 | B_RF_REF_050 | Main Model @ 0.50 | REFERENCE_THRESHOLD | 0 | 1358 | 0.000000 | 2716.000000 | 0.191659 | 0.000000 | 0.788028 |
| COST_1_2 | Mild FN priority | PRE_REGISTERED_DESCRIPTIVE | 2.000000 | C_RF_LOCKED_OPT | Main Model @ Locked (0.1548) | OFFICIAL_LOCKED_POLICY | 1724 | 984 | 0.148049 | 3692.000000 | 0.260532 | -0.359352 | 0.711855 |
| COST_1_2 | Mild FN priority | PRE_REGISTERED_DESCRIPTIVE | 2.000000 | D_ALL_ALERT | All-Alert (All Positive) | BASELINE_EXTREME | 12813 | 0 | 1.000000 | 12813.000000 | 0.904170 | -3.717599 | 0.000000 |
| COST_1_2 | Mild FN priority | PRE_REGISTERED_DESCRIPTIVE | 2.000000 | E_TOP_15PCT_CAP | Exploratory Top 15% Capacity | POST_HOC_EXPLORATORY | 1750 | 982 | 0.150000 | 3714.000000 | 0.262085 | -0.367452 | 0.710138 |
| COST_1_3 | Moderate FN priority | PRE_REGISTERED_DESCRIPTIVE | 3.000000 | A_NO_ALERT | No-Alert (All Negative) | BASELINE_EXTREME | 0 | 1358 | 0.000000 | 4074.000000 | 0.287489 | 0.000000 | 0.682042 |
| COST_1_3 | Moderate FN priority | PRE_REGISTERED_DESCRIPTIVE | 3.000000 | B_RF_REF_050 | Main Model @ 0.50 | REFERENCE_THRESHOLD | 0 | 1358 | 0.000000 | 4074.000000 | 0.287489 | 0.000000 | 0.682042 |
| COST_1_3 | Moderate FN priority | PRE_REGISTERED_DESCRIPTIVE | 3.000000 | C_RF_LOCKED_OPT | Main Model @ Locked (0.1548) | OFFICIAL_LOCKED_POLICY | 1724 | 984 | 0.148049 | 4676.000000 | 0.329970 | -0.147766 | 0.635058 |
| COST_1_3 | Moderate FN priority | PRE_REGISTERED_DESCRIPTIVE | 3.000000 | D_ALL_ALERT | All-Alert (All Positive) | BASELINE_EXTREME | 12813 | 0 | 1.000000 | 12813.000000 | 0.904170 | -2.145066 | 0.000000 |
| COST_1_3 | Moderate FN priority | PRE_REGISTERED_DESCRIPTIVE | 3.000000 | E_TOP_15PCT_CAP | Exploratory Top 15% Capacity | POST_HOC_EXPLORATORY | 1750 | 982 | 0.150000 | 4696.000000 | 0.331381 | -0.152676 | 0.633497 |
| COST_1_5 | High FN priority | PRE_REGISTERED_DESCRIPTIVE | 5.000000 | A_NO_ALERT | No-Alert (All Negative) | BASELINE_EXTREME | 0 | 1358 | 0.000000 | 6790.000000 | 0.479148 | 0.000000 | 0.470069 |
| COST_1_5 | High FN priority | PRE_REGISTERED_DESCRIPTIVE | 5.000000 | B_RF_REF_050 | Main Model @ 0.50 | REFERENCE_THRESHOLD | 0 | 1358 | 0.000000 | 6790.000000 | 0.479148 | 0.000000 | 0.470069 |
| COST_1_5 | High FN priority | PRE_REGISTERED_DESCRIPTIVE | 5.000000 | C_RF_LOCKED_OPT | Main Model @ Locked (0.1548) | OFFICIAL_LOCKED_POLICY | 1724 | 984 | 0.148049 | 6644.000000 | 0.468845 | 0.021502 | 0.481464 |
| COST_1_5 | High FN priority | PRE_REGISTERED_DESCRIPTIVE | 5.000000 | D_ALL_ALERT | All-Alert (All Positive) | BASELINE_EXTREME | 12813 | 0 | 1.000000 | 12813.000000 | 0.904170 | -0.887040 | 0.000000 |
| COST_1_5 | High FN priority | PRE_REGISTERED_DESCRIPTIVE | 5.000000 | E_TOP_15PCT_CAP | Exploratory Top 15% Capacity | POST_HOC_EXPLORATORY | 1750 | 982 | 0.150000 | 6660.000000 | 0.469974 | 0.019146 | 0.480215 |
| COST_1_10 | Very high FN priority | POST_HOC_EXPLORATORY | 10.000000 | A_NO_ALERT | No-Alert (All Negative) | BASELINE_EXTREME | 0 | 1358 | 0.000000 | 13580.000000 | 0.958295 | 0.000000 | -0.059861 |
| COST_1_10 | Very high FN priority | POST_HOC_EXPLORATORY | 10.000000 | B_RF_REF_050 | Main Model @ 0.50 | REFERENCE_THRESHOLD | 0 | 1358 | 0.000000 | 13580.000000 | 0.958295 | 0.000000 | -0.059861 |
| COST_1_10 | Very high FN priority | POST_HOC_EXPLORATORY | 10.000000 | C_RF_LOCKED_OPT | Main Model @ Locked (0.1548) | OFFICIAL_LOCKED_POLICY | 1724 | 984 | 0.148049 | 11564.000000 | 0.816033 | 0.148454 | 0.097479 |
| COST_1_10 | Very high FN priority | POST_HOC_EXPLORATORY | 10.000000 | D_ALL_ALERT | All-Alert (All Positive) | BASELINE_EXTREME | 12813 | 0 | 1.000000 | 12813.000000 | 0.904170 | 0.056480 | 0.000000 |
| COST_1_10 | Very high FN priority | POST_HOC_EXPLORATORY | 10.000000 | E_TOP_15PCT_CAP | Exploratory Top 15% Capacity | POST_HOC_EXPLORATORY | 1750 | 982 | 0.150000 | 11570.000000 | 0.816456 | 0.148012 | 0.097011 |
| COST_1_20 | Extreme FN priority | POST_HOC_EXPLORATORY | 20.000000 | A_NO_ALERT | No-Alert (All Negative) | BASELINE_EXTREME | 0 | 1358 | 0.000000 | 27160.000000 | 1.916590 | 0.000000 | -1.119722 |
| COST_1_20 | Extreme FN priority | POST_HOC_EXPLORATORY | 20.000000 | B_RF_REF_050 | Main Model @ 0.50 | REFERENCE_THRESHOLD | 0 | 1358 | 0.000000 | 27160.000000 | 1.916590 | 0.000000 | -1.119722 |
| COST_1_20 | Extreme FN priority | POST_HOC_EXPLORATORY | 20.000000 | C_RF_LOCKED_OPT | Main Model @ Locked (0.1548) | OFFICIAL_LOCKED_POLICY | 1724 | 984 | 0.148049 | 21404.000000 | 1.510409 | 0.211929 | -0.670491 |
| COST_1_20 | Extreme FN priority | POST_HOC_EXPLORATORY | 20.000000 | D_ALL_ALERT | All-Alert (All Positive) | BASELINE_EXTREME | 12813 | 0 | 1.000000 | 12813.000000 | 0.904170 | 0.528240 | 0.000000 |
| COST_1_20 | Extreme FN priority | POST_HOC_EXPLORATORY | 20.000000 | E_TOP_15PCT_CAP | Exploratory Top 15% Capacity | POST_HOC_EXPLORATORY | 1750 | 982 | 0.150000 | 21390.000000 | 1.509421 | 0.212445 | -0.669398 |

_Chú ý: Đơn vị chi phí tương đối giả định; xem thêm `artifacts/business/cost_analysis/business_cost_assumptions.md`._
