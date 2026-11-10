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

- 最も良い方式は wingopt-cp-cardinality-c1-base(解けた数 1/1、時間の幾何平均 1.83 ms)。
- wingopt の wingopt-cp-cardinality-c1-base が最も良い方式。
- 最も大きい 8x14 で最速は wingopt-cp-cardinality-c1-base(1.83 ms)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-cp-cardinality-c1-base | 1/1 | 1.83 ms | 1.83 ms | 2,247 |
| 2 | wingopt-cp-nolns-c1-base | 1/1 | 1.98 ms | 1.98 ms | 2,083 |
| 3 | wingopt-cp-c1-base | 1/1 | 2.10 ms | 2.10 ms | 2,247 |
| 4 | wingopt-cp-noshift-c1-base | 1/1 | 2.13 ms | 2.13 ms | 2,247 |
| 5 | glpk-c1-base | 1/1 | 2.89 ms | 2.89 ms | 483 |
| 6 | wingopt-cp-cardinality-c2-consecutive | 1/1 | 3.38 ms | 3.38 ms | 7,429 |
| 7 | wingopt-cp-noshift-c2-consecutive | 1/1 | 3.48 ms | 3.48 ms | 7,429 |
| 8 | wingopt-cp-c2-consecutive | 1/1 | 3.72 ms | 3.72 ms | 7,429 |
| 9 | wingopt-cp-nolns-c2-consecutive | 1/1 | 4.10 ms | 4.10 ms | 7,248 |
| 10 | glpk-c2-consecutive | 1/1 | 4.67 ms | 4.67 ms | 505 |
| 11 | glpk-c3-rest-days | 1/1 | 4.73 ms | 4.73 ms | 505 |
| 12 | glpk-c7-locked | 1/1 | 5.77 ms | 5.77 ms | 494 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | glpk-c5-rest-interval | 1/1 | 5.89 ms | 5.89 ms | 530 |
| 14 | glpk-c6-work-range | 1/1 | 6.02 ms | 6.02 ms | 530 |
| 15 | glpk-c4-forbidden-pair | 1/1 | 6.13 ms | 6.13 ms | 529 |
| 16 | wingopt-c1-base | 1/1 | 0.013 s | 0.013 s | 527 |
| 17 | scip-c1-base | 1/1 | 0.014 s | 0.014 s | 150 |
| 18 | wingopt-cp-lower-c1-base | 1/1 | 0.014 s | 0.014 s | 29,745 |
| 19 | wingopt-cp-lower-c2-consecutive | 1/1 | 0.014 s | 0.014 s | 41,254 |
| 20 | wingopt-c2-consecutive | 1/1 | 0.019 s | 0.019 s | 514 |
| 21 | highs-c1-base | 1/1 | 0.020 s | 0.020 s | 125 |
| 22 | wingopt-c4-forbidden-pair | 1/1 | 0.021 s | 0.021 s | 544 |
| 23 | wingopt-c5-rest-interval | 1/1 | 0.022 s | 0.022 s | 538 |
| 24 | wingopt-c6-work-range | 1/1 | 0.023 s | 0.023 s | 532 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-c3-rest-days | 1/1 | 0.023 s | 0.023 s | 526 |
| 26 | wingopt-c7-locked | 1/1 | 0.026 s | 0.026 s | 444 |
| 27 | cbc-c1-base | 1/1 | 0.031 s | 0.031 s | 0 |
| 28 | highs-c2-consecutive | 1/1 | 0.033 s | 0.033 s | 145 |
| 29 | highs-c4-forbidden-pair | 1/1 | 0.035 s | 0.035 s | 180 |
| 30 | scip-c4-forbidden-pair | 1/1 | 0.035 s | 0.035 s | 206 |
| 31 | glpk-o1-pattern | 1/1 | 0.035 s | 0.035 s | 762 |
| 32 | scip-c2-consecutive | 1/1 | 0.036 s | 0.036 s | 219 |
| 33 | cbc-c3-rest-days | 1/1 | 0.039 s | 0.039 s | 0 |
| 34 | cbc-c2-consecutive | 1/1 | 0.039 s | 0.039 s | 0 |
| 35 | scip-c3-rest-days | 1/1 | 0.040 s | 0.040 s | 178 |
| 36 | cbc-c4-forbidden-pair | 1/1 | 0.040 s | 0.040 s | 0 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(4/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 37 | highs-c7-locked | 1/1 | 0.042 s | 0.042 s | 285 |
| 38 | highs-c3-rest-days | 1/1 | 0.047 s | 0.047 s | 158 |
| 39 | highs-c5-rest-interval | 1/1 | 0.052 s | 0.052 s | 303 |
| 40 | highs-c6-work-range | 1/1 | 0.056 s | 0.056 s | 335 |
| 41 | scip-c6-work-range | 1/1 | 0.056 s | 0.056 s | 245 |
| 42 | cbc-c5-rest-interval | 1/1 | 0.057 s | 0.057 s | 0 |
| 43 | cbc-c7-locked | 1/1 | 0.057 s | 0.057 s | 0 |
| 44 | cbc-c6-work-range | 1/1 | 0.061 s | 0.061 s | 0 |
| 45 | scip-c7-locked | 1/1 | 0.061 s | 0.061 s | 248 |
| 46 | wingopt-cp-nolns-c5-rest-interval | 1/1 | 0.067 s | 0.067 s | 228,678 |
| 47 | scip-c5-rest-interval | 1/1 | 0.068 s | 0.068 s | 305 |
| 48 | wingopt-cp-nolns-c4-forbidden-pair | 1/1 | 0.071 s | 0.071 s | 206,303 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(5/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 49 | wingopt-cp-noshift-c5-rest-interval | 1/1 | 0.083 s | 0.083 s | 297,438 |
| 50 | wingopt-cp-c4-forbidden-pair | 1/1 | 0.084 s | 0.084 s | 264,973 |
| 51 | wingopt-cp-cardinality-c3-rest-days | 1/1 | 0.085 s | 0.085 s | 254,021 |
| 52 | wingopt-cp-nolns-c3-rest-days | 1/1 | 0.086 s | 0.086 s | 193,230 |
| 53 | wingopt-cp-cardinality-c4-forbidden-pair | 1/1 | 0.088 s | 0.088 s | 264,973 |
| 54 | wingopt-cp-lower-c5-rest-interval | 1/1 | 0.098 s | 0.098 s | 370,702 |
| 55 | wingopt-cp-c3-rest-days | 1/1 | 0.099 s | 0.099 s | 254,021 |
| 56 | wingopt-cp-lower-c4-forbidden-pair | 1/1 | 0.105 s | 0.105 s | 329,731 |
| 57 | glpk-o4-deviation | 1/1 | 0.107 s | 0.107 s | 1,070 |
| 58 | wingopt-o1-pattern | 1/1 | 0.108 s | 0.108 s | 1,002 |
| 59 | wingopt-cp-noshift-c4-forbidden-pair | 1/1 | 0.110 s | 0.110 s | 264,973 |
| 60 | wingopt-cp-cardinality-c5-rest-interval | 1/1 | 0.110 s | 0.110 s | 297,438 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(6/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 61 | glpk-o5-shift-fairness | 1/1 | 0.121 s | 0.121 s | 1,030 |
| 62 | wingopt-cp-lower-c3-rest-days | 1/1 | 0.131 s | 0.131 s | 335,396 |
| 63 | wingopt-cp-c5-rest-interval | 1/1 | 0.136 s | 0.136 s | 297,438 |
| 64 | wingopt-cp-noshift-c3-rest-days | 1/1 | 0.155 s | 0.155 s | 254,021 |
| 65 | scip-o1-pattern | 1/1 | 0.174 s | 0.174 s | 509 |
| 66 | highs-o1-pattern | 1/1 | 0.181 s | 0.181 s | 473 |
| 67 | highs-o5-shift-fairness | 1/1 | 0.254 s | 0.254 s | 814 |
| 68 | highs-o4-deviation | 1/1 | 0.293 s | 0.293 s | 541 |
| 69 | scip-o4-deviation | 1/1 | 0.308 s | 0.308 s | 800 |
| 70 | scip-o5-shift-fairness | 1/1 | 0.355 s | 0.355 s | 820 |
| 71 | cbc-o1-pattern | 1/1 | 0.374 s | 0.374 s | 6 |
| 72 | wingopt-o4-deviation | 1/1 | 0.406 s | 0.406 s | 3,610 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(7/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 73 | wingopt-o5-shift-fairness | 1/1 | 0.470 s | 0.470 s | 4,205 |
| 74 | glpk-o2-preferred-pair | 1/1 | 0.501 s | 0.501 s | 3,431 |
| 75 | cbc-o4-deviation | 1/1 | 0.639 s | 0.639 s | 173 |
| 76 | glpk-o3-overstaffing | 1/1 | 0.646 s | 0.646 s | 5,206 |
| 77 | cbc-o5-shift-fairness | 1/1 | 0.654 s | 0.654 s | 124 |
| 78 | highs-o2-preferred-pair | 1/1 | 0.741 s | 0.741 s | 1,138 |
| 79 | highs-o3-overstaffing | 1/1 | 0.773 s | 0.773 s | 1,099 |
| 80 | scip-o2-preferred-pair | 1/1 | 0.886 s | 0.886 s | 928 |
| 81 | scip-o3-overstaffing | 1/1 | 0.964 s | 0.964 s | 1,266 |
| 82 | wingopt-o3-overstaffing | 1/1 | 1.055 s | 1.055 s | 9,493 |
| 83 | wingopt-o2-preferred-pair | 1/1 | 1.119 s | 1.119 s | 10,434 |
| 84 | cbc-o3-overstaffing | 1/1 | 1.229 s | 1.229 s | 2,137 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(8/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 85 | cbc-o2-preferred-pair | 1/1 | 1.255 s | 1.255 s | 2,166 |
| 86 | cpsat-c1-base | 1/1 | 3.468 s | 3.468 s | - |
| 87 | cpsat-c4-forbidden-pair | 1/1 | 3.908 s | 3.908 s | - |
| 88 | cpsat-c3-rest-days | 1/1 | 4.746 s | 4.746 s | - |
| 89 | cpsat-c2-consecutive | 1/1 | 5.433 s | 5.433 s | - |
| 90 | wingopt-cp-lower-c7-locked | 1/1 | 8.900 s | 8.900 s | 15,400,773 |
| 91 | wingopt-cp-c7-locked | 1/1 | 12.4 s | 12.4 s | 24,857,154 |
| 92 | cpsat-c7-locked | 1/1 | 13.4 s | 13.4 s | - |
| 93 | cpsat-c5-rest-interval | 1/1 | 23.1 s | 23.1 s | - |
| 94 | wingopt-cp-noshift-c7-locked | 1/1 | 24.4 s | 24.4 s | 35,453,028 |
| 95 | wingopt-cp-linear-bound-c1-base | 0/1 | - | 30.0 s | - |
| 96 | wingopt-cp-linear-bound-c2-consecutive | 0/1 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(9/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 97 | wingopt-cp-linear-bound-c3-rest-days | 0/1 | - | 30.0 s | - |
| 98 | wingopt-cp-linear-bound-c4-forbidden-pair | 0/1 | - | 30.0 s | - |
| 99 | wingopt-cp-linear-bound-c5-rest-interval | 0/1 | - | 30.0 s | - |
| 100 | wingopt-cp-c6-work-range | 0/1 | - | 30.0 s | - |
| 101 | wingopt-cp-cardinality-c6-work-range | 0/1 | - | 30.0 s | - |
| 102 | wingopt-cp-linear-bound-c6-work-range | 0/1 | - | 30.0 s | - |
| 103 | wingopt-cp-noshift-c6-work-range | 0/1 | - | 30.0 s | - |
| 104 | wingopt-cp-lower-c6-work-range | 0/1 | - | 30.0 s | - |
| 105 | wingopt-cp-nolns-c6-work-range | 0/1 | - | 30.0 s | - |
| 106 | cpsat-c6-work-range | 0/1 | - | 30.0 s | - |
| 107 | wingopt-cp-cardinality-c7-locked | 0/1 | - | 30.0 s | - |
| 108 | wingopt-cp-linear-bound-c7-locked | 0/1 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(10/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 109 | wingopt-cp-nolns-c7-locked | 0/1 | - | 30.0 s | - |
| 110 | wingopt-cp-o1-pattern | 0/1 | - | 30.0 s | - |
| 111 | wingopt-cp-cardinality-o1-pattern | 0/1 | - | 30.0 s | - |
| 112 | wingopt-cp-linear-bound-o1-pattern | 0/1 | - | 30.0 s | - |
| 113 | wingopt-cp-noshift-o1-pattern | 0/1 | - | 30.0 s | - |
| 114 | wingopt-cp-lower-o1-pattern | 0/1 | - | 30.0 s | - |
| 115 | wingopt-cp-nolns-o1-pattern | 0/1 | - | 30.0 s | - |
| 116 | cpsat-o1-pattern | 0/1 | - | 30.0 s | - |
| 117 | wingopt-cp-o2-preferred-pair | 0/1 | - | 30.0 s | - |
| 118 | wingopt-cp-cardinality-o2-preferred-pair | 0/1 | - | 30.0 s | - |
| 119 | wingopt-cp-linear-bound-o2-preferred-pair | 0/1 | - | 30.0 s | - |
| 120 | wingopt-cp-noshift-o2-preferred-pair | 0/1 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(11/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 121 | wingopt-cp-lower-o2-preferred-pair | 0/1 | - | 30.0 s | - |
| 122 | wingopt-cp-nolns-o2-preferred-pair | 0/1 | - | 30.0 s | - |
| 123 | cpsat-o2-preferred-pair | 0/1 | - | 30.0 s | - |
| 124 | wingopt-cp-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 125 | wingopt-cp-cardinality-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 126 | wingopt-cp-linear-bound-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 127 | wingopt-cp-noshift-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 128 | wingopt-cp-lower-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 129 | wingopt-cp-nolns-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 130 | cpsat-o3-overstaffing | 0/1 | - | 30.0 s | - |
| 131 | wingopt-cp-o4-deviation | 0/1 | - | 30.0 s | - |
| 132 | wingopt-cp-cardinality-o4-deviation | 0/1 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(12/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 133 | wingopt-cp-linear-bound-o4-deviation | 0/1 | - | 30.0 s | - |
| 134 | wingopt-cp-noshift-o4-deviation | 0/1 | - | 30.0 s | - |
| 135 | wingopt-cp-lower-o4-deviation | 0/1 | - | 30.0 s | - |
| 136 | wingopt-cp-nolns-o4-deviation | 0/1 | - | 30.0 s | - |
| 137 | cpsat-o4-deviation | 0/1 | - | 30.0 s | - |
| 138 | wingopt-cp-o5-shift-fairness | 0/1 | - | 30.0 s | - |
| 139 | wingopt-cp-cardinality-o5-shift-fairness | 0/1 | - | 30.0 s | - |
| 140 | wingopt-cp-linear-bound-o5-shift-fairness | 0/1 | - | 30.0 s | - |
| 141 | wingopt-cp-noshift-o5-shift-fairness | 0/1 | - | 30.0 s | - |
| 142 | wingopt-cp-lower-o5-shift-fairness | 0/1 | - | 30.0 s | - |
| 143 | wingopt-cp-nolns-o5-shift-fairness | 0/1 | - | 30.0 s | - |
| 144 | cpsat-o5-shift-fairness | 0/1 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(13/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 145 | wingopt-ls | 0/1 | - | 30.0 s | - |
| 146 | wingopt-lp | 0/1 | - | 30.0 s | - |
| 147 | glop | 0/1 | - | 30.0 s | - |
| 148 | pdlp | 0/1 | - | 30.0 s | - |
| 149 | clp | 0/1 | - | 30.0 s | - |

---


## 問題

対象期間の日ごとに、メンバーをシフト種別(または「休み」)にちょうど 1 つ割り当てて、役職ごとの必要人数を満たしながら、人件費や希望の反映度といった目的を最適化する問題です。割当の等式はどの問題でも同じ形ですが、連勤の上限・休息間隔・NG ペア・公平性など、現場でよく効く制約・目的項の**候補が多く、どれを有効にするかを実行時(YAML の `variants`)で選ぶ**点がこの問題の特徴です。定式化そのものは一般化割当問題に近い単純な 0-1 の等式・不等式なので、候補が増えたときに探索の速さがどれだけ落ちるかを見るのに向いています。(解説:[shift_scheduling.md](../problems/shift_scheduling.md))

![解の例](shift_scheduling_constraints/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-cardinality-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-nolns-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-noshift-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable | ✓最適 1 |
| glpk-c1-base | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-cardinality-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-noshift-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-nolns-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| glpk-c2-consecutive | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| glpk-c3-rest-days | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| glpk-c7-locked | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk-c5-rest-interval | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| glpk-c6-work-range | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| glpk-c4-forbidden-pair | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable | ✓最適 1 |
| scip-c1-base | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-lower-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-lower-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| highs-c1-base | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-c1-base | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable | ✓最適 1 |
| highs-c2-consecutive | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| highs-c4-forbidden-pair | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| scip-c4-forbidden-pair | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| glpk-o1-pattern | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-c2-consecutive | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| cbc-c3-rest-days | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| cbc-c2-consecutive | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| scip-c3-rest-days | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| cbc-c4-forbidden-pair | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(4/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs-c7-locked | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-c3-rest-days | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| highs-c5-rest-interval | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| highs-c6-work-range | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| scip-c6-work-range | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| cbc-c5-rest-interval | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| cbc-c7-locked | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-c6-work-range | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| scip-c7-locked | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-nolns-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| scip-c5-rest-interval | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-nolns-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(5/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-noshift-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-cp-cardinality-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-cp-nolns-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-cp-cardinality-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-cp-lower-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-cp-lower-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| glpk-o4-deviation | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-noshift-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-cp-cardinality-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(6/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk-o5-shift-fairness | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-lower-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-cp-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-noshift-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| scip-o1-pattern | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o1-pattern | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o5-shift-fairness | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o4-deviation | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o4-deviation | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o5-shift-fairness | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o1-pattern | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(7/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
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

---

<!-- _class: dense -->

## 比べた定式化とソルバー(8/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc-o2-preferred-pair | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cpsat-c1-base | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable | ✓最適 1 |
| cpsat-c4-forbidden-pair | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| cpsat-c3-rest-days | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| cpsat-c2-consecutive | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-lower-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cpsat-c7-locked | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cpsat-c5-rest-interval | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-noshift-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-linear-bound-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work | △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(9/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-linear-bound-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | △実行可能(最適と未証明) 1 |
| wingopt-cp-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| wingopt-cp-cardinality-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| wingopt-cp-noshift-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| wingopt-cp-lower-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| wingopt-cp-nolns-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| cpsat-c6-work-range | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| wingopt-cp-cardinality-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(10/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-nolns-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-cardinality-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-noshift-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-lower-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-nolns-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o1-pattern | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-cardinality-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-noshift-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(11/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-lower-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-nolns-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o2-preferred-pair | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-cardinality-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-noshift-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-lower-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-nolns-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o3-overstaffing | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-cardinality-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(12/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-linear-bound-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-noshift-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-lower-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-nolns-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o4-deviation | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-cardinality-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-noshift-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-lower-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| wingopt-cp-nolns-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |
| cpsat-o5-shift-fairness | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(13/13)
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

## 詳細:インスタンスごとの値(1/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-cardinality-c1-base | ✓ 1.83 ms(1/1) |
| wingopt-cp-nolns-c1-base | ✓ 1.98 ms(1/1) |
| wingopt-cp-c1-base | ✓ 2.10 ms(1/1) |
| wingopt-cp-noshift-c1-base | ✓ 2.13 ms(1/1) |
| glpk-c1-base | ✓ 2.89 ms(1/1) |
| wingopt-cp-cardinality-c2-consecutive | ✓ 3.38 ms(1/1) |
| wingopt-cp-noshift-c2-consecutive | ✓ 3.48 ms(1/1) |
| wingopt-cp-c2-consecutive | ✓ 3.72 ms(1/1) |
| wingopt-cp-nolns-c2-consecutive | ✓ 4.10 ms(1/1) |
| glpk-c2-consecutive | ✓ 4.67 ms(1/1) |
| glpk-c3-rest-days | ✓ 4.73 ms(1/1) |
| glpk-c7-locked | ✓ 5.77 ms(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| glpk-c5-rest-interval | ✓ 5.89 ms(1/1) |
| glpk-c6-work-range | ✓ 6.02 ms(1/1) |
| glpk-c4-forbidden-pair | ✓ 6.13 ms(1/1) |
| wingopt-c1-base | ✓ 0.013 s(1/1) |
| scip-c1-base | ✓ 0.014 s(1/1) |
| wingopt-cp-lower-c1-base | ✓ 0.014 s(1/1) |
| wingopt-cp-lower-c2-consecutive | ✓ 0.014 s(1/1) |
| wingopt-c2-consecutive | ✓ 0.019 s(1/1) |
| highs-c1-base | ✓ 0.020 s(1/1) |
| wingopt-c4-forbidden-pair | ✓ 0.021 s(1/1) |
| wingopt-c5-rest-interval | ✓ 0.022 s(1/1) |
| wingopt-c6-work-range | ✓ 0.023 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-c3-rest-days | ✓ 0.023 s(1/1) |
| wingopt-c7-locked | ✓ 0.026 s(1/1) |
| cbc-c1-base | ✓ 0.031 s(1/1) |
| highs-c2-consecutive | ✓ 0.033 s(1/1) |
| highs-c4-forbidden-pair | ✓ 0.035 s(1/1) |
| scip-c4-forbidden-pair | ✓ 0.035 s(1/1) |
| glpk-o1-pattern | ✓ 0.035 s(1/1) |
| scip-c2-consecutive | ✓ 0.036 s(1/1) |
| cbc-c3-rest-days | ✓ 0.039 s(1/1) |
| cbc-c2-consecutive | ✓ 0.039 s(1/1) |
| scip-c3-rest-days | ✓ 0.040 s(1/1) |
| cbc-c4-forbidden-pair | ✓ 0.040 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(4/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| highs-c7-locked | ✓ 0.042 s(1/1) |
| highs-c3-rest-days | ✓ 0.047 s(1/1) |
| highs-c5-rest-interval | ✓ 0.052 s(1/1) |
| highs-c6-work-range | ✓ 0.056 s(1/1) |
| scip-c6-work-range | ✓ 0.056 s(1/1) |
| cbc-c5-rest-interval | ✓ 0.057 s(1/1) |
| cbc-c7-locked | ✓ 0.057 s(1/1) |
| cbc-c6-work-range | ✓ 0.061 s(1/1) |
| scip-c7-locked | ✓ 0.061 s(1/1) |
| wingopt-cp-nolns-c5-rest-interval | ✓ 0.067 s(1/1) |
| scip-c5-rest-interval | ✓ 0.068 s(1/1) |
| wingopt-cp-nolns-c4-forbidden-pair | ✓ 0.071 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(5/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-noshift-c5-rest-interval | ✓ 0.083 s(1/1) |
| wingopt-cp-c4-forbidden-pair | ✓ 0.084 s(1/1) |
| wingopt-cp-cardinality-c3-rest-days | ✓ 0.085 s(1/1) |
| wingopt-cp-nolns-c3-rest-days | ✓ 0.086 s(1/1) |
| wingopt-cp-cardinality-c4-forbidden-pair | ✓ 0.088 s(1/1) |
| wingopt-cp-lower-c5-rest-interval | ✓ 0.098 s(1/1) |
| wingopt-cp-c3-rest-days | ✓ 0.099 s(1/1) |
| wingopt-cp-lower-c4-forbidden-pair | ✓ 0.105 s(1/1) |
| glpk-o4-deviation | ✓ 0.107 s(1/1) |
| wingopt-o1-pattern | ✓ 0.108 s(1/1) |
| wingopt-cp-noshift-c4-forbidden-pair | ✓ 0.110 s(1/1) |
| wingopt-cp-cardinality-c5-rest-interval | ✓ 0.110 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(6/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| glpk-o5-shift-fairness | ✓ 0.121 s(1/1) |
| wingopt-cp-lower-c3-rest-days | ✓ 0.131 s(1/1) |
| wingopt-cp-c5-rest-interval | ✓ 0.136 s(1/1) |
| wingopt-cp-noshift-c3-rest-days | ✓ 0.155 s(1/1) |
| scip-o1-pattern | ✓ 0.174 s(1/1) |
| highs-o1-pattern | ✓ 0.181 s(1/1) |
| highs-o5-shift-fairness | ✓ 0.254 s(1/1) |
| highs-o4-deviation | ✓ 0.293 s(1/1) |
| scip-o4-deviation | ✓ 0.308 s(1/1) |
| scip-o5-shift-fairness | ✓ 0.355 s(1/1) |
| cbc-o1-pattern | ✓ 0.374 s(1/1) |
| wingopt-o4-deviation | ✓ 0.406 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(7/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-o5-shift-fairness | ✓ 0.470 s(1/1) |
| glpk-o2-preferred-pair | ✓ 0.501 s(1/1) |
| cbc-o4-deviation | ✓ 0.639 s(1/1) |
| glpk-o3-overstaffing | ✓ 0.646 s(1/1) |
| cbc-o5-shift-fairness | ✓ 0.654 s(1/1) |
| highs-o2-preferred-pair | ✓ 0.741 s(1/1) |
| highs-o3-overstaffing | ✓ 0.773 s(1/1) |
| scip-o2-preferred-pair | ✓ 0.886 s(1/1) |
| scip-o3-overstaffing | ✓ 0.964 s(1/1) |
| wingopt-o3-overstaffing | ✓ 1.055 s(1/1) |
| wingopt-o2-preferred-pair | ✓ 1.119 s(1/1) |
| cbc-o3-overstaffing | ✓ 1.229 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(8/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| cbc-o2-preferred-pair | ✓ 1.255 s(1/1) |
| cpsat-c1-base | ✓ 3.468 s(1/1) |
| cpsat-c4-forbidden-pair | ✓ 3.908 s(1/1) |
| cpsat-c3-rest-days | ✓ 4.746 s(1/1) |
| cpsat-c2-consecutive | ✓ 5.433 s(1/1) |
| wingopt-cp-lower-c7-locked | ✓ 8.900 s(1/1) |
| wingopt-cp-c7-locked | ✓ 12.4 s(1/1) |
| cpsat-c7-locked | ✓ 13.4 s(1/1) |
| cpsat-c5-rest-interval | ✓ 23.1 s(1/1) |
| wingopt-cp-noshift-c7-locked | ✓ 24.4 s(1/1) |
| wingopt-cp-linear-bound-c1-base | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c2-consecutive | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(9/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-linear-bound-c3-rest-days | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c4-forbidden-pair | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c5-rest-interval | △実行可能(最適と未証明) |
| wingopt-cp-c6-work-range | △実行可能(最適と未証明) |
| wingopt-cp-cardinality-c6-work-range | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c6-work-range | △実行可能(最適と未証明) |
| wingopt-cp-noshift-c6-work-range | △実行可能(最適と未証明) |
| wingopt-cp-lower-c6-work-range | △実行可能(最適と未証明) |
| wingopt-cp-nolns-c6-work-range | △実行可能(最適と未証明) |
| cpsat-c6-work-range | △実行可能(最適と未証明) |
| wingopt-cp-cardinality-c7-locked | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c7-locked | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(10/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-nolns-c7-locked | △実行可能(最適と未証明) |
| wingopt-cp-o1-pattern | △実行可能(最適と未証明) |
| wingopt-cp-cardinality-o1-pattern | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-o1-pattern | △実行可能(最適と未証明) |
| wingopt-cp-noshift-o1-pattern | △実行可能(最適と未証明) |
| wingopt-cp-lower-o1-pattern | △実行可能(最適と未証明) |
| wingopt-cp-nolns-o1-pattern | △実行可能(最適と未証明) |
| cpsat-o1-pattern | △実行可能(最適と未証明) |
| wingopt-cp-o2-preferred-pair | △実行可能(最適と未証明) |
| wingopt-cp-cardinality-o2-preferred-pair | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-o2-preferred-pair | △実行可能(最適と未証明) |
| wingopt-cp-noshift-o2-preferred-pair | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(11/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-lower-o2-preferred-pair | △実行可能(最適と未証明) |
| wingopt-cp-nolns-o2-preferred-pair | △実行可能(最適と未証明) |
| cpsat-o2-preferred-pair | △実行可能(最適と未証明) |
| wingopt-cp-o3-overstaffing | △実行可能(最適と未証明) |
| wingopt-cp-cardinality-o3-overstaffing | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-o3-overstaffing | △実行可能(最適と未証明) |
| wingopt-cp-noshift-o3-overstaffing | △実行可能(最適と未証明) |
| wingopt-cp-lower-o3-overstaffing | △実行可能(最適と未証明) |
| wingopt-cp-nolns-o3-overstaffing | △実行可能(最適と未証明) |
| cpsat-o3-overstaffing | △実行可能(最適と未証明) |
| wingopt-cp-o4-deviation | △実行可能(最適と未証明) |
| wingopt-cp-cardinality-o4-deviation | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(12/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-linear-bound-o4-deviation | △実行可能(最適と未証明) |
| wingopt-cp-noshift-o4-deviation | △実行可能(最適と未証明) |
| wingopt-cp-lower-o4-deviation | △実行可能(最適と未証明) |
| wingopt-cp-nolns-o4-deviation | △実行可能(最適と未証明) |
| cpsat-o4-deviation | △実行可能(最適と未証明) |
| wingopt-cp-o5-shift-fairness | △実行可能(最適と未証明) |
| wingopt-cp-cardinality-o5-shift-fairness | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-o5-shift-fairness | △実行可能(最適と未証明) |
| wingopt-cp-noshift-o5-shift-fairness | △実行可能(最適と未証明) |
| wingopt-cp-lower-o5-shift-fairness | △実行可能(最適と未証明) |
| wingopt-cp-nolns-o5-shift-fairness | △実行可能(最適と未証明) |
| cpsat-o5-shift-fairness | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(13/13)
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
| 実行した期間 | 2026-11-04T16:33:26+00:00 〜 2026-11-05T20:14:22+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 044c435023046088c547eb95ec80514d77be64fd(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `e65648f551f4e786ae5b1cf52b3fe88034120859+dirty`・wingopt `044c435023046088c547eb95ec80514d77be64fd(release)` |
