# 10_PERMUTATION_IMPORTANCE_REPORT — PERMUTATION IMPORTANCE (SCORING = AVERAGE PRECISION)

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

- Baseline AP: Validation (`n=11560`) = `0.216009`, Test (`n=14171`) = `0.171554` (`n_repeats=5`, giữ nguyên negative ΔAP).

## Top 20 Raw Permutation AP — Validation

| Raw_Feature_Name | Baseline_AP | Mean_Permuted_AP | Mean_Delta_AP | Std_Delta_AP | Median_Delta_AP | Min_Delta_AP | Max_Delta_AP | N_Repeats | Population | Epistemic_Status | Runtime_Sec | Rank_Permutation_AP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| n_items | 0.216009 | 0.205008 | 0.011001 | 0.001479 | 0.011733 | 0.008762 | 0.012249 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 1 |
| total_freight | 0.216009 | 0.213227 | 0.002781 | 0.003000 | 0.002579 | -0.001142 | 0.006320 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 2 |
| customer_state_clean | 0.216009 | 0.213235 | 0.002774 | 0.000939 | 0.002559 | 0.001871 | 0.004061 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 3 |
| route_pair | 0.216009 | 0.213675 | 0.002333 | 0.000787 | 0.002142 | 0.001516 | 0.003337 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 4 |
| distance_x_freight | 0.216009 | 0.214219 | 0.001790 | 0.001895 | 0.001733 | -0.000051 | 0.004505 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 5 |
| primary_seller_state | 0.216009 | 0.214458 | 0.001551 | 0.000649 | 0.001535 | 0.000866 | 0.002293 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 6 |
| is_multi_seller | 0.216009 | 0.214855 | 0.001154 | 0.002472 | 0.001795 | -0.002874 | 0.003299 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 7 |
| freight_per_item | 0.216009 | 0.214948 | 0.001061 | 0.000441 | 0.001012 | 0.000456 | 0.001525 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 8 |
| remaining_promised_delivery_time_at_t1_days | 0.216009 | 0.215019 | 0.000990 | 0.000463 | 0.000889 | 0.000537 | 0.001643 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 9 |
| n_distinct_products | 0.216009 | 0.215135 | 0.000874 | 0.000244 | 0.000888 | 0.000566 | 0.001152 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 10 |
| estimated_delivery_day_of_week | 0.216009 | 0.215167 | 0.000841 | 0.000329 | 0.000874 | 0.000310 | 0.001146 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 11 |
| min_seller_customer_distance_km | 0.216009 | 0.215215 | 0.000794 | 0.001215 | 0.001593 | -0.000657 | 0.001802 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 12 |
| primary_seller_distance_km | 0.216009 | 0.215288 | 0.000721 | 0.000517 | 0.000781 | 0.000049 | 0.001225 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 13 |
| freight_ratio | 0.216009 | 0.215316 | 0.000693 | 0.000422 | 0.000581 | 0.000161 | 0.001301 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 14 |
| is_multi_category | 0.216009 | 0.215505 | 0.000504 | 0.000483 | 0.000539 | -0.000219 | 0.001139 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 15 |
| purchase_hour | 0.216009 | 0.215589 | 0.000420 | 0.000242 | 0.000372 | 0.000140 | 0.000689 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 16 |
| promised_days_per_100km | 0.216009 | 0.215721 | 0.000288 | 0.000451 | 0.000403 | -0.000373 | 0.000813 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 17 |
| total_payment_value | 0.216009 | 0.215750 | 0.000259 | 0.001409 | 0.000904 | -0.002152 | 0.001359 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 18 |
| primary_item_price | 0.216009 | 0.215770 | 0.000238 | 0.000292 | 0.000069 | -0.000022 | 0.000669 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 19 |
| n_distinct_categories | 0.216009 | 0.215782 | 0.000227 | 0.000392 | 0.000205 | -0.000202 | 0.000741 | 5 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 260.451473 | 20 |

## Grouped Permutation AP

| Feature_Group_ID | Baseline_AP | Mean_Permuted_AP | Mean_Delta_AP | Std_Delta_AP | Median_Delta_AP | Min_Delta_AP | Max_Delta_AP | N_Repeats | Feature_Group | N_Raw_Features | Population | Epistemic_Status | Rank_Group_Permutation_AP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GRP_COMPLEXITY | 0.216009 | 0.153382 | 0.062627 | 0.002620 | 0.063255 | 0.058231 | 0.064910 | 5 | Order Basket Complexity | 6 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 1 |
| GRP_GEO_ROUTE | 0.216009 | 0.198952 | 0.017057 | 0.005357 | 0.017966 | 0.009215 | 0.023454 | 5 | Geography & Haversine Distance | 12 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 2 |
| GRP_VALUE_FREIGHT | 0.216009 | 0.207378 | 0.008630 | 0.001238 | 0.008460 | 0.007134 | 0.009910 | 5 | Price & Freight Features | 9 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 3 |
| GRP_PROMISED_SLA | 0.216009 | 0.213901 | 0.002108 | 0.000943 | 0.002208 | 0.000818 | 0.003384 | 5 | Promised Delivery Window | 3 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 4 |
| GRP_PRODUCT_PHYS | 0.216009 | 0.214617 | 0.001391 | 0.001065 | 0.001016 | 0.000128 | 0.002606 | 5 | Product Physical & Category | 14 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 5 |
| GRP_TIME_T0_T1 | 0.216009 | 0.215980 | 0.000029 | 0.000743 | 0.000202 | -0.000938 | 0.000944 | 5 | Time Features (T0 & T1) | 13 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 6 |
| GRP_INTERACTIONS | 0.216009 | 0.217131 | -0.001123 | 0.000743 | -0.001404 | -0.001821 | 0.000060 | 5 | Domain Interactions | 2 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 7 |
| GRP_PAYMENT_T1 | 0.216009 | 0.217144 | -0.001136 | 0.001647 | -0.002009 | -0.002343 | 0.001661 | 5 | Payment Features (T1) | 7 | Effective_Validation | PRE_REGISTERED_DESCRIPTIVE | 8 |
| GRP_COMPLEXITY | 0.171554 | 0.122898 | 0.048655 | 0.004175 | 0.049925 | 0.041485 | 0.051912 | 5 | Order Basket Complexity | 6 | Nominal_Test | POST_HOC_EXPLORATORY | 1 |
| GRP_GEO_ROUTE | 0.171554 | 0.165773 | 0.005780 | 0.004848 | 0.005422 | 0.000658 | 0.011084 | 5 | Geography & Haversine Distance | 12 | Nominal_Test | POST_HOC_EXPLORATORY | 2 |
| GRP_PRODUCT_PHYS | 0.171554 | 0.167022 | 0.004531 | 0.002255 | 0.004380 | 0.001251 | 0.007542 | 5 | Product Physical & Category | 14 | Nominal_Test | POST_HOC_EXPLORATORY | 3 |
| GRP_VALUE_FREIGHT | 0.171554 | 0.167408 | 0.004145 | 0.003678 | 0.003644 | -0.000647 | 0.009312 | 5 | Price & Freight Features | 9 | Nominal_Test | POST_HOC_EXPLORATORY | 4 |
| GRP_PROMISED_SLA | 0.171554 | 0.169090 | 0.002463 | 0.000671 | 0.002382 | 0.001700 | 0.003526 | 5 | Promised Delivery Window | 3 | Nominal_Test | POST_HOC_EXPLORATORY | 5 |
| GRP_PAYMENT_T1 | 0.171554 | 0.170410 | 0.001144 | 0.000910 | 0.000864 | 0.000011 | 0.002257 | 5 | Payment Features (T1) | 7 | Nominal_Test | POST_HOC_EXPLORATORY | 6 |
| GRP_TIME_T0_T1 | 0.171554 | 0.170463 | 0.001091 | 0.001084 | 0.000982 | -0.000163 | 0.002488 | 5 | Time Features (T0 & T1) | 13 | Nominal_Test | POST_HOC_EXPLORATORY | 7 |
| GRP_INTERACTIONS | 0.171554 | 0.171253 | 0.000300 | 0.000358 | 0.000224 | -0.000058 | 0.000897 | 5 | Domain Interactions | 2 | Nominal_Test | POST_HOC_EXPLORATORY | 8 |

## Replay Check

| Check | Seed | Repeats | Max_Abs_Delta_AP_Diff | Status |
| --- | --- | --- | --- | --- |
| Permutation_Replay_First_5_Features_Val | 42 | 5 | 0.000000 | PASS |
