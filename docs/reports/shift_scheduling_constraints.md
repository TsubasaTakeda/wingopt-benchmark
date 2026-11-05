---
marp: true
paginate: true
title: "shift_scheduling_constraints"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# shift_scheduling_constraints

シフト計画問題で制約・目的項の候補を 1 つずつ足し、どの候補が探索を遅くするかを MIP・CP のソルバーで比べる

## 結論

- 最も良い方式は glpk-c1-base(解けた数 1/1、時間の幾何平均 2.89 ms)。
- wingopt で最も良いのは wingopt-c1-base(解けた数 1/1、シフト付きの時間で glpk-c1-base の 4.2 倍)。
- 最も大きい 8x14 で最速は glpk-c1-base(2.89 ms)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/8)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glpk-c1-base | 1/1 | 2.89 ms | 2.89 ms | 483 |
| 2 | glpk-c2-consecutive | 1/1 | 4.67 ms | 4.67 ms | 505 |
| 3 | glpk-c3-rest-days | 1/1 | 4.73 ms | 4.73 ms | 505 |
| 4 | glpk-c7-locked | 1/1 | 5.77 ms | 5.77 ms | 494 |
| 5 | glpk-c5-rest-interval | 1/1 | 5.89 ms | 5.89 ms | 530 |
| 6 | glpk-c6-work-range | 1/1 | 6.02 ms | 6.02 ms | 530 |
| 7 | glpk-c4-forbidden-pair | 1/1 | 6.13 ms | 6.13 ms | 529 |
| 8 | wingopt-c1-base | 1/1 | 0.012 s | 0.012 s | 527 |
| 9 | scip-c1-base | 1/1 | 0.014 s | 0.014 s | 150 |
| 10 | wingopt-c7-locked | 1/1 | 0.015 s | 0.015 s | 444 |
| 11 | wingopt-c2-consecutive | 1/1 | 0.018 s | 0.018 s | 514 |
| 12 | wingopt-c3-rest-days | 1/1 | 0.019 s | 0.019 s | 526 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/8)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | highs-c1-base | 1/1 | 0.020 s | 0.020 s | 125 |
| 14 | wingopt-c6-work-range | 1/1 | 0.022 s | 0.022 s | 532 |
| 15 | wingopt-c5-rest-interval | 1/1 | 0.025 s | 0.025 s | 538 |
| 16 | wingopt-c4-forbidden-pair | 1/1 | 0.025 s | 0.025 s | 544 |
| 17 | cbc-c1-base | 1/1 | 0.031 s | 0.031 s | 0 |
| 18 | highs-c2-consecutive | 1/1 | 0.033 s | 0.033 s | 145 |
| 19 | highs-c4-forbidden-pair | 1/1 | 0.035 s | 0.035 s | 180 |
| 20 | scip-c4-forbidden-pair | 1/1 | 0.035 s | 0.035 s | 206 |
| 21 | glpk-o1-pattern | 1/1 | 0.035 s | 0.035 s | 762 |
| 22 | scip-c2-consecutive | 1/1 | 0.036 s | 0.036 s | 219 |
| 23 | cbc-c3-rest-days | 1/1 | 0.039 s | 0.039 s | 0 |
| 24 | cbc-c2-consecutive | 1/1 | 0.039 s | 0.039 s | 0 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/8)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | scip-c3-rest-days | 1/1 | 0.040 s | 0.040 s | 178 |
| 26 | cbc-c4-forbidden-pair | 1/1 | 0.040 s | 0.040 s | 0 |
| 27 | highs-c7-locked | 1/1 | 0.042 s | 0.042 s | 285 |
| 28 | highs-c3-rest-days | 1/1 | 0.047 s | 0.047 s | 158 |
| 29 | highs-c5-rest-interval | 1/1 | 0.052 s | 0.052 s | 303 |
| 30 | highs-c6-work-range | 1/1 | 0.056 s | 0.056 s | 335 |
| 31 | scip-c6-work-range | 1/1 | 0.056 s | 0.056 s | 245 |
| 32 | cbc-c5-rest-interval | 1/1 | 0.057 s | 0.057 s | 0 |
| 33 | cbc-c7-locked | 1/1 | 0.057 s | 0.057 s | 0 |
| 34 | cbc-c6-work-range | 1/1 | 0.061 s | 0.061 s | 0 |
| 35 | scip-c7-locked | 1/1 | 0.061 s | 0.061 s | 248 |
| 36 | scip-c5-rest-interval | 1/1 | 0.068 s | 0.068 s | 305 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(4/8)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 37 | wingopt-o1-pattern | 1/1 | 0.089 s | 0.089 s | 1,002 |
| 38 | glpk-o4-deviation | 1/1 | 0.107 s | 0.107 s | 1,070 |
| 39 | glpk-o5-shift-fairness | 1/1 | 0.121 s | 0.121 s | 1,030 |
| 40 | scip-o1-pattern | 1/1 | 0.174 s | 0.174 s | 509 |
| 41 | highs-o1-pattern | 1/1 | 0.181 s | 0.181 s | 473 |
| 42 | highs-o5-shift-fairness | 1/1 | 0.254 s | 0.254 s | 814 |
| 43 | highs-o4-deviation | 1/1 | 0.293 s | 0.293 s | 541 |
| 44 | scip-o4-deviation | 1/1 | 0.308 s | 0.308 s | 800 |
| 45 | scip-o5-shift-fairness | 1/1 | 0.355 s | 0.355 s | 820 |
| 46 | cbc-o1-pattern | 1/1 | 0.374 s | 0.374 s | 6 |
| 47 | wingopt-o4-deviation | 1/1 | 0.414 s | 0.414 s | 3,610 |
| 48 | wingopt-o5-shift-fairness | 1/1 | 0.476 s | 0.476 s | 4,205 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(5/8)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 49 | glpk-o2-preferred-pair | 1/1 | 0.501 s | 0.501 s | 3,431 |
| 50 | cbc-o4-deviation | 1/1 | 0.639 s | 0.639 s | 173 |
| 51 | glpk-o3-overstaffing | 1/1 | 0.646 s | 0.646 s | 5,206 |
| 52 | cbc-o5-shift-fairness | 1/1 | 0.654 s | 0.654 s | 124 |
| 53 | highs-o2-preferred-pair | 1/1 | 0.741 s | 0.741 s | 1,138 |
| 54 | highs-o3-overstaffing | 1/1 | 0.773 s | 0.773 s | 1,099 |
| 55 | scip-o2-preferred-pair | 1/1 | 0.886 s | 0.886 s | 928 |
| 56 | scip-o3-overstaffing | 1/1 | 0.964 s | 0.964 s | 1,266 |
| 57 | wingopt-o3-overstaffing | 1/1 | 1.033 s | 1.033 s | 9,493 |
| 58 | wingopt-o2-preferred-pair | 1/1 | 1.050 s | 1.050 s | 10,434 |
| 59 | cbc-o3-overstaffing | 1/1 | 1.229 s | 1.229 s | 2,137 |
| 60 | cbc-o2-preferred-pair | 1/1 | 1.255 s | 1.255 s | 2,166 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(6/8)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 61 | cpsat-c1-base | 1/1 | 3.468 s | 3.468 s | - |
| 62 | cpsat-c4-forbidden-pair | 1/1 | 3.908 s | 3.908 s | - |
| 63 | cpsat-c3-rest-days | 1/1 | 4.746 s | 4.746 s | - |
| 64 | cpsat-c2-consecutive | 1/1 | 5.433 s | 5.433 s | - |
| 65 | cpsat-c7-locked | 1/1 | 13.4 s | 13.4 s | - |
| 66 | cpsat-c5-rest-interval | 1/1 | 23.1 s | 23.1 s | - |
| 67 | wingopt-cp-c1-base | 0/1 | - | 30.0 s | - |
| 68 | wingopt-cp-c2-consecutive | 0/1 | - | 30.0 s | - |
| 69 | wingopt-cp-c3-rest-days | 0/1 | - | 30.0 s | - |
| 70 | wingopt-cp-c4-forbidden-pair | 0/1 | - | 30.0 s | - |
| 71 | wingopt-cp-c5-rest-interval | 0/1 | - | 30.0 s | - |
| 72 | wingopt-cp-c6-work-range | 0/1 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(7/8)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 73 | cpsat-c6-work-range | 0/1 | - | 30.0 s | - |
| 74 | wingopt-cp-c7-locked | 0/1 | - | 30.0 s | - |
| 75 | wingopt-cp-o1-pattern | 0/1 | - | 30.0 s | - |
| 76 | cpsat-o1-pattern | 0/1 | - | 30.0 s | - |
| 77 | wingopt-cp-o2-preferred-pair | 0/1 | - | 30.0 s | - |
| 78 | cpsat-o2-preferred-pair | 0/1 | - | 30.0 s | - |
| 79 | wingopt-cp-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 80 | cpsat-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 81 | wingopt-cp-o4-deviation | 0/1 | - | 30.0 s | - |
| 82 | cpsat-o4-deviation | 0/1 | - | 30.0 s | - |
| 83 | wingopt-cp-o5-shift-fairness | 0/1 | - | 30.0 s | - |
| 84 | cpsat-o5-shift-fairness | 0/1 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(8/8)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 85 | wingopt-ls | 0/1 | - | 30.0 s | - |
| 86 | wingopt-lp | 0/1 | - | 30.0 s | - |
| 87 | glop | 0/1 | - | 30.0 s | - |
| 88 | pdlp | 0/1 | - | 30.0 s | - |
| 89 | clp | 0/1 | - | 30.0 s | - |

---


## 問題

対象期間の日ごとに、メンバーをシフト種別(または「休み」)にちょうど 1 つ割り当てて、役職ごとの必要人数を満たしながら、人件費や希望の反映度といった目的を最適化する問題です。割当の等式はどの問題でも同じ形ですが、連勤の上限・休息間隔・NG ペア・公平性など、現場でよく効く制約・目的項の**候補が多く、どれを有効にするかを実行時(YAML の `variants`)で選ぶ**点がこの問題の特徴です。定式化そのものは一般化割当問題に近い単純な 0-1 の等式・不等式なので、候補が増えたときに探索の速さがどれだけ落ちるかを見るのに向いています。(解説:[shift_scheduling.md](../problems/shift_scheduling.md))

![解の例](shift_scheduling_constraints/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/8)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk-c1-base | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable | ✓最適 1 |
| glpk-c2-consecutive | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| glpk-c3-rest-days | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| glpk-c7-locked | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| glpk-c5-rest-interval | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| glpk-c6-work-range | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| glpk-c4-forbidden-pair | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable | ✓最適 1 |
| scip-c1-base | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/8)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs-c1-base | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| wingopt-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| cbc-c1-base | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable | ✓最適 1 |
| highs-c2-consecutive | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| highs-c4-forbidden-pair | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| scip-c4-forbidden-pair | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| glpk-o1-pattern | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-c2-consecutive | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| cbc-c3-rest-days | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| cbc-c2-consecutive | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/8)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| scip-c3-rest-days | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| cbc-c4-forbidden-pair | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| highs-c7-locked | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-c3-rest-days | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| highs-c5-rest-interval | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| highs-c6-work-range | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| scip-c6-work-range | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| cbc-c5-rest-interval | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| cbc-c7-locked | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-c6-work-range | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| scip-c7-locked | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-c5-rest-interval | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(4/8)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| glpk-o4-deviation | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| glpk-o5-shift-fairness | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o1-pattern | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o1-pattern | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o5-shift-fairness | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o4-deviation | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o4-deviation | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o5-shift-fairness | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o1-pattern | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(5/8)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk-o2-preferred-pair | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o4-deviation | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| glpk-o3-overstaffing | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o5-shift-fairness | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o2-preferred-pair | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o3-overstaffing | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o2-preferred-pair | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o3-overstaffing | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o3-overstaffing | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o2-preferred-pair | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(6/8)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cpsat-c1-base | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable | ✓最適 1 |
| cpsat-c4-forbidden-pair | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| cpsat-c3-rest-days | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| cpsat-c2-consecutive | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| cpsat-c7-locked | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cpsat-c5-rest-interval | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable | △実行可能(最適と未証明) 1 |
| wingopt-cp-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work | △実行可能(最適と未証明) 1 |
| wingopt-cp-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | △実行可能(最適と未証明) 1 |
| wingopt-cp-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | △実行可能(最適と未証明) 1 |
| wingopt-cp-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | △実行可能(最適と未証明) 1 |
| wingopt-cp-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(7/8)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cpsat-c6-work-range | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| wingopt-cp-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o1-pattern | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o2-preferred-pair | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o3-overstaffing | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o4-deviation | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o5-shift-fairness | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(8/8)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-ls | wingopt | `daily_assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 1 |
| wingopt-lp | wingopt | `daily_assignment/wingopt` | wingopt.lp | 既定 | —非対応 1 |
| glop | Google | `daily_assignment/ortools` | glop | 既定 | —非対応 1 |
| pdlp | Google | `daily_assignment/ortools` | pdlp | 既定 | —非対応 1 |
| clp | COIN-OR | `daily_assignment/ortools` | clp | 既定 | —非対応 1 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](shift_scheduling_constraints/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](shift_scheduling_constraints/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](shift_scheduling_constraints/scaling.svg)

---

## 詳細:反復回数

![反復回数](shift_scheduling_constraints/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](shift_scheduling_constraints/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/8)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| glpk-c1-base | ✓ 2.89 ms(1/1) |
| glpk-c2-consecutive | ✓ 4.67 ms(1/1) |
| glpk-c3-rest-days | ✓ 4.73 ms(1/1) |
| glpk-c7-locked | ✓ 5.77 ms(1/1) |
| glpk-c5-rest-interval | ✓ 5.89 ms(1/1) |
| glpk-c6-work-range | ✓ 6.02 ms(1/1) |
| glpk-c4-forbidden-pair | ✓ 6.13 ms(1/1) |
| wingopt-c1-base | ✓ 0.012 s(1/1) |
| scip-c1-base | ✓ 0.014 s(1/1) |
| wingopt-c7-locked | ✓ 0.015 s(1/1) |
| wingopt-c2-consecutive | ✓ 0.018 s(1/1) |
| wingopt-c3-rest-days | ✓ 0.019 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/8)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| highs-c1-base | ✓ 0.020 s(1/1) |
| wingopt-c6-work-range | ✓ 0.022 s(1/1) |
| wingopt-c5-rest-interval | ✓ 0.025 s(1/1) |
| wingopt-c4-forbidden-pair | ✓ 0.025 s(1/1) |
| cbc-c1-base | ✓ 0.031 s(1/1) |
| highs-c2-consecutive | ✓ 0.033 s(1/1) |
| highs-c4-forbidden-pair | ✓ 0.035 s(1/1) |
| scip-c4-forbidden-pair | ✓ 0.035 s(1/1) |
| glpk-o1-pattern | ✓ 0.035 s(1/1) |
| scip-c2-consecutive | ✓ 0.036 s(1/1) |
| cbc-c3-rest-days | ✓ 0.039 s(1/1) |
| cbc-c2-consecutive | ✓ 0.039 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/8)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| scip-c3-rest-days | ✓ 0.040 s(1/1) |
| cbc-c4-forbidden-pair | ✓ 0.040 s(1/1) |
| highs-c7-locked | ✓ 0.042 s(1/1) |
| highs-c3-rest-days | ✓ 0.047 s(1/1) |
| highs-c5-rest-interval | ✓ 0.052 s(1/1) |
| highs-c6-work-range | ✓ 0.056 s(1/1) |
| scip-c6-work-range | ✓ 0.056 s(1/1) |
| cbc-c5-rest-interval | ✓ 0.057 s(1/1) |
| cbc-c7-locked | ✓ 0.057 s(1/1) |
| cbc-c6-work-range | ✓ 0.061 s(1/1) |
| scip-c7-locked | ✓ 0.061 s(1/1) |
| scip-c5-rest-interval | ✓ 0.068 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(4/8)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-o1-pattern | ✓ 0.089 s(1/1) |
| glpk-o4-deviation | ✓ 0.107 s(1/1) |
| glpk-o5-shift-fairness | ✓ 0.121 s(1/1) |
| scip-o1-pattern | ✓ 0.174 s(1/1) |
| highs-o1-pattern | ✓ 0.181 s(1/1) |
| highs-o5-shift-fairness | ✓ 0.254 s(1/1) |
| highs-o4-deviation | ✓ 0.293 s(1/1) |
| scip-o4-deviation | ✓ 0.308 s(1/1) |
| scip-o5-shift-fairness | ✓ 0.355 s(1/1) |
| cbc-o1-pattern | ✓ 0.374 s(1/1) |
| wingopt-o4-deviation | ✓ 0.414 s(1/1) |
| wingopt-o5-shift-fairness | ✓ 0.476 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(5/8)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| glpk-o2-preferred-pair | ✓ 0.501 s(1/1) |
| cbc-o4-deviation | ✓ 0.639 s(1/1) |
| glpk-o3-overstaffing | ✓ 0.646 s(1/1) |
| cbc-o5-shift-fairness | ✓ 0.654 s(1/1) |
| highs-o2-preferred-pair | ✓ 0.741 s(1/1) |
| highs-o3-overstaffing | ✓ 0.773 s(1/1) |
| scip-o2-preferred-pair | ✓ 0.886 s(1/1) |
| scip-o3-overstaffing | ✓ 0.964 s(1/1) |
| wingopt-o3-overstaffing | ✓ 1.033 s(1/1) |
| wingopt-o2-preferred-pair | ✓ 1.050 s(1/1) |
| cbc-o3-overstaffing | ✓ 1.229 s(1/1) |
| cbc-o2-preferred-pair | ✓ 1.255 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(6/8)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| cpsat-c1-base | ✓ 3.468 s(1/1) |
| cpsat-c4-forbidden-pair | ✓ 3.908 s(1/1) |
| cpsat-c3-rest-days | ✓ 4.746 s(1/1) |
| cpsat-c2-consecutive | ✓ 5.433 s(1/1) |
| cpsat-c7-locked | ✓ 13.4 s(1/1) |
| cpsat-c5-rest-interval | ✓ 23.1 s(1/1) |
| wingopt-cp-c1-base | △実行可能(最適と未証明) |
| wingopt-cp-c2-consecutive | △実行可能(最適と未証明) |
| wingopt-cp-c3-rest-days | △実行可能(最適と未証明) |
| wingopt-cp-c4-forbidden-pair | △実行可能(最適と未証明) |
| wingopt-cp-c5-rest-interval | △実行可能(最適と未証明) |
| wingopt-cp-c6-work-range | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(7/8)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| cpsat-c6-work-range | △実行可能(最適と未証明) |
| wingopt-cp-c7-locked | △実行可能(最適と未証明) |
| wingopt-cp-o1-pattern | △実行可能(最適と未証明) |
| cpsat-o1-pattern | △実行可能(最適と未証明) |
| wingopt-cp-o2-preferred-pair | △実行可能(最適と未証明) |
| cpsat-o2-preferred-pair | △実行可能(最適と未証明) |
| wingopt-cp-o3-overstaffing | △実行可能(最適と未証明) |
| cpsat-o3-overstaffing | △実行可能(最適と未証明) |
| wingopt-cp-o4-deviation | △実行可能(最適と未証明) |
| cpsat-o4-deviation | △実行可能(最適と未証明) |
| wingopt-cp-o5-shift-fairness | △実行可能(最適と未証明) |
| cpsat-o5-shift-fairness | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(8/8)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-ls | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 |
| glop | —非対応 |
| pdlp | —非対応 |
| clp | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | shift_scheduling |
| 時間制限 | 30.0 秒(total) |
| スレッド数 | 1 |
| seed | 0(繰り返し 1 回) |
| インスタンス | 8x14 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-04T16:32:48+00:00 〜 2026-11-04T16:49:51+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 235a6fed1d32cdcbd5ae4f6214e6b63737be6e00(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `46c649766a82a69297655cc6a964667966641b4b`・wingopt `235a6fed1d32cdcbd5ae4f6214e6b63737be6e00(release)` |
