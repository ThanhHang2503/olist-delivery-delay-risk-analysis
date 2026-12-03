# 04_SEGMENT_LEVEL_ERROR_AND_CONCENTRATION_REPORT — PHÂN TÍCH LỖI & ĐÓNG GÓP THEO PHÂN KHÚC NGHIỆP VỤ

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Đóng góp FN & FP (Pareto theo phân khúc, trích Top rows)

| Segment_Type | Segment_Label | N_Orders | FN | FN_Contribution | Cumulative_FN_Contribution | FP | FP_Contribution | Cumulative_FP_Contribution | FNR | FPR | Denominator_Reliability_Flag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Time_Month_T1 | 2018-08 | 6369 | 453 | 0.460366 | 0.460366 | 630 | 0.365429 | 0.831206 | 0.738989 | 0.109451 | OK |
| Time_Month_T1 | 2018-07 | 5452 | 379 | 0.385163 | 0.845528 | 803 | 0.465777 | 0.465777 | 0.713748 | 0.163178 | OK |
| Time_Month_T1 | 2018-06 | 2350 | 152 | 0.154472 | 1.000000 | 291 | 0.168794 | 1.000000 | 0.710280 | 0.136236 | OK |
| Time_Weekend | Weekday_Purchase | 10990 | 776 | 0.788618 | 0.788618 | 1315 | 0.762761 | 0.762761 | 0.721190 | 0.132641 | OK |
| Time_Weekend | Weekend_Purchase | 3181 | 208 | 0.211382 | 1.000000 | 409 | 0.237239 | 1.000000 | 0.737589 | 0.141083 | OK |
| Geography_Customer_State | SP | 6631 | 510 | 0.518293 | 0.518293 | 442 | 0.256381 | 0.256381 | 0.799373 | 0.073753 | OK |
| Geography_Customer_State | MG | 1547 | 112 | 0.113821 | 0.632114 | 124 | 0.071926 | 0.551624 | 0.783217 | 0.088319 | OK |
| Geography_Customer_State | RJ | 1585 | 97 | 0.098577 | 0.730691 | 385 | 0.223318 | 0.479698 | 0.557471 | 0.272856 | OK |
| Geography_Customer_State | RS | 698 | 42 | 0.042683 | 0.773374 | 77 | 0.044664 | 0.698956 | 0.688525 | 0.120879 | OK |
| Geography_Customer_State | PR | 724 | 38 | 0.038618 | 0.811992 | 73 | 0.042343 | 0.741299 | 0.760000 | 0.108309 | OK |
| Geography_Customer_State | SC | 457 | 29 | 0.029472 | 0.841463 | 54 | 0.031323 | 0.812645 | 0.805556 | 0.128266 | OK |
| Geography_Customer_State | BA | 452 | 28 | 0.028455 | 0.869919 | 87 | 0.050464 | 0.654292 | 0.636364 | 0.213235 | OK |
| Geography_Customer_State | DF | 348 | 27 | 0.027439 | 0.897358 | 27 | 0.015661 | 0.890371 | 0.794118 | 0.085987 | OK |
| Geography_Customer_State | GO | 258 | 26 | 0.026423 | 0.923780 | 27 | 0.015661 | 0.906032 | 0.866667 | 0.118421 | OK |
| Geography_Customer_State | ES | 263 | 18 | 0.018293 | 0.942073 | 13 | 0.007541 | 0.979698 | 0.720000 | 0.054622 | OK |
| Geography_Customer_State | PE | 234 | 11 | 0.011179 | 0.953252 | 90 | 0.052204 | 0.603828 | 0.478261 | 0.426540 | OK |
| Geography_Customer_State | CE | 162 | 7 | 0.007114 | 0.960366 | 69 | 0.040023 | 0.781323 | 0.538462 | 0.463087 | OK |
| Geography_Customer_State | MS | 97 | 7 | 0.007114 | 0.967480 | 15 | 0.008701 | 0.964037 | 0.538462 | 0.178571 | OK |
| Geography_Customer_State | MA | 80 | 6 | 0.006098 | 0.973577 | 35 | 0.020302 | 0.854988 | 0.400000 | 0.538462 | OK |
| Geography_Customer_State | PB | 90 | 6 | 0.006098 | 0.979675 | 38 | 0.022042 | 0.834687 | 0.500000 | 0.487179 | OK |
| Geography_Customer_State | MT | 108 | 4 | 0.004065 | 0.983740 | 13 | 0.007541 | 0.987239 | 0.444444 | 0.131313 | LOW_POS_DENOM<10 |
| Geography_Customer_State | AM | 22 | 3 | 0.003049 | 0.992886 | 2 | 0.001160 | 0.997680 | 0.750000 | 0.111111 | LOW_TOTAL_N<30/LOW_POS_DENOM<10/LOW_PRED_POS<10 |
| Geography_Customer_State | PI | 57 | 3 | 0.003049 | 0.989837 | 20 | 0.011601 | 0.945476 | 0.333333 | 0.416667 | LOW_POS_DENOM<10 |
| Geography_Customer_State | PA | 114 | 3 | 0.003049 | 0.986789 | 34 | 0.019722 | 0.874710 | 0.333333 | 0.323810 | LOW_POS_DENOM<10 |
| Geography_Customer_State | RN | 61 | 2 | 0.002033 | 0.994919 | 23 | 0.013341 | 0.933875 | 0.666667 | 0.396552 | LOW_POS_DENOM<10 |

## Chỉ số chi tiết theo phân khúc (có cờ LOW_DENOMINATOR khi mẫu <30 hoặc positive <10)

| Segment_Type | Segment_Label | N_Orders | N_Positive | FPR | FNR | Recall_Pos | Precision_Pos | FN_Contribution | Denominator_Reliability_Flag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Time_Month_T1 | 2018-08 | 6369 | 613 | 0.109451 | 0.738989 | 0.261011 | 0.202532 | 0.460366 | OK |
| Time_Month_T1 | 2018-07 | 5452 | 531 | 0.163178 | 0.713748 | 0.286252 | 0.159162 | 0.385163 | OK |
| Time_Month_T1 | 2018-06 | 2350 | 214 | 0.136236 | 0.710280 | 0.289720 | 0.175637 | 0.154472 | OK |
| Time_Weekend | Weekday_Purchase | 10990 | 1076 | 0.132641 | 0.721190 | 0.278810 | 0.185759 | 0.788618 | OK |
| Time_Weekend | Weekend_Purchase | 3181 | 282 | 0.141083 | 0.737589 | 0.262411 | 0.153209 | 0.211382 | OK |
| Geography_Customer_State | SP | 6631 | 638 | 0.073753 | 0.799373 | 0.200627 | 0.224561 | 0.518293 | OK |
| Geography_Customer_State | RJ | 1585 | 174 | 0.272856 | 0.557471 | 0.442529 | 0.166667 | 0.098577 | OK |
| Geography_Customer_State | MG | 1547 | 143 | 0.088319 | 0.783217 | 0.216783 | 0.200000 | 0.113821 | OK |
| Geography_Customer_State | PR | 724 | 50 | 0.108309 | 0.760000 | 0.240000 | 0.141176 | 0.038618 | OK |
| Geography_Customer_State | RS | 698 | 61 | 0.120879 | 0.688525 | 0.311475 | 0.197917 | 0.042683 | OK |
| Geography_Customer_State | SC | 457 | 36 | 0.128266 | 0.805556 | 0.194444 | 0.114754 | 0.029472 | OK |
| Geography_Customer_State | BA | 452 | 44 | 0.213235 | 0.636364 | 0.363636 | 0.155340 | 0.028455 | OK |
| Geography_Customer_State | DF | 348 | 34 | 0.085987 | 0.794118 | 0.205882 | 0.205882 | 0.027439 | OK |
| Geography_Customer_State | ES | 263 | 25 | 0.054622 | 0.720000 | 0.280000 | 0.350000 | 0.018293 | OK |
| Geography_Customer_State | GO | 258 | 30 | 0.118421 | 0.866667 | 0.133333 | 0.129032 | 0.026423 | OK |
| Geography_Customer_State | PE | 234 | 23 | 0.426540 | 0.478261 | 0.521739 | 0.117647 | 0.011179 | OK |
| Geography_Customer_State | CE | 162 | 13 | 0.463087 | 0.538462 | 0.461538 | 0.080000 | 0.007114 | OK |
| Geography_Customer_State | PA | 114 | 9 | 0.323810 | 0.333333 | 0.666667 | 0.150000 | 0.003049 | LOW_POS_DENOM<10 |
| Geography_Customer_State | MT | 108 | 9 | 0.131313 | 0.444444 | 0.555556 | 0.277778 | 0.004065 | LOW_POS_DENOM<10 |
| Geography_Customer_State | MS | 97 | 13 | 0.178571 | 0.538462 | 0.461538 | 0.285714 | 0.007114 | OK |
| Geography_Customer_State | PB | 90 | 12 | 0.487179 | 0.500000 | 0.500000 | 0.136364 | 0.006098 | OK |
| Geography_Customer_State | MA | 80 | 15 | 0.538462 | 0.400000 | 0.600000 | 0.204545 | 0.006098 | OK |
| Geography_Customer_State | RN | 61 | 3 | 0.396552 | 0.666667 | 0.333333 | 0.041667 | 0.002033 | LOW_POS_DENOM<10 |
| Geography_Customer_State | PI | 57 | 9 | 0.416667 | 0.333333 | 0.666667 | 0.230769 | 0.003049 | LOW_POS_DENOM<10 |
| Geography_Customer_State | SE | 52 | 4 | 0.354167 | 0.250000 | 0.750000 | 0.150000 | 0.001016 | LOW_POS_DENOM<10 |
| Geography_Customer_State | AL | 46 | 4 | 0.595238 | 0.250000 | 0.750000 | 0.107143 | 0.001016 | LOW_POS_DENOM<10 |
| Geography_Customer_State | TO | 39 | 2 | 0.378378 | 1.000000 | 0.000000 | 0.000000 | 0.002033 | LOW_POS_DENOM<10 |
| Geography_Customer_State | RO | 26 | 3 | 0.521739 | 0.333333 | 0.666667 | 0.142857 | 0.001016 | LOW_TOTAL_N<30/LOW_POS_DENOM<10 |
| Geography_Customer_State | AM | 22 | 4 | 0.111111 | 0.750000 | 0.250000 | 0.333333 | 0.003049 | LOW_TOTAL_N<30/LOW_POS_DENOM<10/LOW_PRED_POS<10 |
| Geography_Customer_State | AP | 9 | 0 | 0.444444 | NaN | NaN | 0.000000 | 0.000000 | LOW_TOTAL_N<30/LOW_POS_DENOM<10/LOW_PRED_POS<10 |
| Geography_Customer_State | AC | 7 | 0 | 0.285714 | NaN | NaN | 0.000000 | 0.000000 | LOW_TOTAL_N<30/LOW_POS_DENOM<10/LOW_PRED_POS<10 |
| Geography_Customer_State | RR | 4 | 0 | 0.500000 | NaN | NaN | 0.000000 | 0.000000 | LOW_TOTAL_N<30/LOW_POS_DENOM<10/LOW_PRED_POS<10 |
| Geography_Seller_State | SP | 9834 | 944 | 0.141957 | 0.725636 | 0.274364 | 0.170283 | 0.696138 | OK |
| Geography_Seller_State | PR | 1091 | 91 | 0.115000 | 0.780220 | 0.219780 | 0.148148 | 0.072154 | OK |
| Geography_Seller_State | MG | 973 | 71 | 0.085366 | 0.676056 | 0.323944 | 0.230000 | 0.048780 | OK |
