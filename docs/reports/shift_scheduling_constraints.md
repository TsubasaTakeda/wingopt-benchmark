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

- 最も良い方式は wingopt-cp-noshift-c1-base(解けた数 1/1、時間の幾何平均 2.02 ms)。
- wingopt の wingopt-cp-noshift-c1-base が最も良い方式。
- 最も大きい 8x14 で最速は wingopt-cp-noshift-c1-base(2.02 ms)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-cp-noshift-c1-base | 1/1 | 2.02 ms | 2.02 ms | 2,247 |
| 2 | wingopt-cp-nolns-c1-base | 1/1 | 2.09 ms | 2.09 ms | 2,083 |
| 3 | wingopt-cp-cardinality-c1-base | 1/1 | 2.44 ms | 2.44 ms | 2,247 |
| 4 | glpk-c1-base | 1/1 | 2.89 ms | 2.89 ms | 483 |
| 5 | wingopt-cp-cardinality-c2-consecutive | 1/1 | 3.88 ms | 3.87 ms | 7,429 |
| 6 | wingopt-cp-c2-consecutive | 1/1 | 4.05 ms | 4.06 ms | 7,429 |
| 7 | wingopt-cp-noshift-c2-consecutive | 1/1 | 4.24 ms | 4.24 ms | 7,429 |
| 8 | wingopt-cp-nolns-c2-consecutive | 1/1 | 4.26 ms | 4.26 ms | 7,248 |
| 9 | glpk-c2-consecutive | 1/1 | 4.55 ms | 4.55 ms | 505 |
| 10 | wingopt-cp-c1-base | 1/1 | 5.14 ms | 5.14 ms | 2,247 |
| 11 | glpk-c4-forbidden-pair | 1/1 | 5.43 ms | 5.43 ms | 529 |
| 12 | glpk-c7-locked | 1/1 | 5.68 ms | 5.68 ms | 494 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | glpk-c3-rest-days | 1/1 | 5.88 ms | 5.88 ms | 505 |
| 14 | glpk-c6-work-range | 1/1 | 6.89 ms | 6.89 ms | 530 |
| 15 | glpk-c5-rest-interval | 1/1 | 7.83 ms | 7.83 ms | 530 |
| 16 | wingopt-cp-lower-c1-base | 1/1 | 0.014 s | 0.014 s | 29,745 |
| 17 | wingopt-cp-lower-c2-consecutive | 1/1 | 0.014 s | 0.014 s | 41,254 |
| 18 | scip-c1-base | 1/1 | 0.015 s | 0.015 s | 150 |
| 19 | wingopt-c7-locked | 1/1 | 0.020 s | 0.020 s | 537 |
| 20 | wingopt-c2-consecutive | 1/1 | 0.020 s | 0.020 s | 518 |
| 21 | wingopt-c1-base | 1/1 | 0.022 s | 0.022 s | 531 |
| 22 | highs-c1-base | 1/1 | 0.022 s | 0.022 s | 125 |
| 23 | wingopt-c3-rest-days | 1/1 | 0.023 s | 0.023 s | 548 |
| 24 | wingopt-c6-work-range | 1/1 | 0.024 s | 0.024 s | 542 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-c5-rest-interval | 1/1 | 0.024 s | 0.024 s | 524 |
| 26 | wingopt-c4-forbidden-pair | 1/1 | 0.029 s | 0.029 s | 547 |
| 27 | cbc-c1-base | 1/1 | 0.030 s | 0.030 s | 0 |
| 28 | glpk-o1-pattern | 1/1 | 0.033 s | 0.033 s | 762 |
| 29 | highs-c4-forbidden-pair | 1/1 | 0.036 s | 0.036 s | 180 |
| 30 | cbc-c2-consecutive | 1/1 | 0.039 s | 0.039 s | 0 |
| 31 | cbc-c4-forbidden-pair | 1/1 | 0.042 s | 0.042 s | 0 |
| 32 | scip-c4-forbidden-pair | 1/1 | 0.042 s | 0.042 s | 206 |
| 33 | highs-c2-consecutive | 1/1 | 0.042 s | 0.042 s | 145 |
| 34 | highs-c3-rest-days | 1/1 | 0.043 s | 0.043 s | 158 |
| 35 | scip-c2-consecutive | 1/1 | 0.049 s | 0.049 s | 219 |
| 36 | cbc-c3-rest-days | 1/1 | 0.051 s | 0.051 s | 0 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(4/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 37 | cbc-c7-locked | 1/1 | 0.052 s | 0.052 s | 0 |
| 38 | highs-c5-rest-interval | 1/1 | 0.054 s | 0.054 s | 303 |
| 39 | wingopt-cp-nolns-c5-rest-interval | 1/1 | 0.055 s | 0.055 s | 185,776 |
| 40 | cbc-c5-rest-interval | 1/1 | 0.056 s | 0.056 s | 0 |
| 41 | scip-c6-work-range | 1/1 | 0.057 s | 0.057 s | 245 |
| 42 | highs-c7-locked | 1/1 | 0.060 s | 0.060 s | 285 |
| 43 | wingopt-cp-nolns-c4-forbidden-pair | 1/1 | 0.062 s | 0.062 s | 149,431 |
| 44 | cbc-c6-work-range | 1/1 | 0.063 s | 0.063 s | 0 |
| 45 | scip-c7-locked | 1/1 | 0.063 s | 0.063 s | 248 |
| 46 | scip-c3-rest-days | 1/1 | 0.066 s | 0.066 s | 178 |
| 47 | highs-c6-work-range | 1/1 | 0.066 s | 0.066 s | 335 |
| 48 | scip-c5-rest-interval | 1/1 | 0.069 s | 0.069 s | 305 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(5/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 49 | wingopt-cp-c4-forbidden-pair | 1/1 | 0.070 s | 0.070 s | 216,149 |
| 50 | wingopt-cp-noshift-c4-forbidden-pair | 1/1 | 0.071 s | 0.071 s | 216,149 |
| 51 | wingopt-cp-lower-c5-rest-interval | 1/1 | 0.084 s | 0.084 s | 305,794 |
| 52 | wingopt-cp-c3-rest-days | 1/1 | 0.085 s | 0.085 s | 213,426 |
| 53 | wingopt-cp-noshift-c3-rest-days | 1/1 | 0.088 s | 0.088 s | 213,426 |
| 54 | wingopt-cp-cardinality-c4-forbidden-pair | 1/1 | 0.091 s | 0.091 s | 216,149 |
| 55 | wingopt-cp-cardinality-c3-rest-days | 1/1 | 0.091 s | 0.091 s | 213,426 |
| 56 | wingopt-cp-cardinality-c5-rest-interval | 1/1 | 0.092 s | 0.092 s | 325,258 |
| 57 | wingopt-cp-noshift-c5-rest-interval | 1/1 | 0.093 s | 0.093 s | 325,258 |
| 58 | wingopt-cp-lower-c4-forbidden-pair | 1/1 | 0.094 s | 0.094 s | 278,205 |
| 59 | glpk-o4-deviation | 1/1 | 0.105 s | 0.105 s | 1,070 |
| 60 | glpk-o5-shift-fairness | 1/1 | 0.107 s | 0.107 s | 1,030 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(6/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 61 | wingopt-cp-c5-rest-interval | 1/1 | 0.116 s | 0.116 s | 325,258 |
| 62 | wingopt-cp-lower-c3-rest-days | 1/1 | 0.139 s | 0.139 s | 272,148 |
| 63 | scip-o1-pattern | 1/1 | 0.180 s | 0.180 s | 509 |
| 64 | wingopt-o1-pattern | 1/1 | 0.184 s | 0.184 s | 1,633 |
| 65 | wingopt-cp-nolns-c3-rest-days | 1/1 | 0.186 s | 0.186 s | 154,260 |
| 66 | highs-o1-pattern | 1/1 | 0.208 s | 0.208 s | 473 |
| 67 | highs-o5-shift-fairness | 1/1 | 0.234 s | 0.234 s | 814 |
| 68 | scip-o4-deviation | 1/1 | 0.336 s | 0.336 s | 800 |
| 69 | scip-o5-shift-fairness | 1/1 | 0.352 s | 0.352 s | 820 |
| 70 | glpk-o2-preferred-pair | 1/1 | 0.507 s | 0.507 s | 3,431 |
| 71 | cbc-o1-pattern | 1/1 | 0.529 s | 0.529 s | 6 |
| 72 | cbc-o4-deviation | 1/1 | 0.592 s | 0.592 s | 173 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(7/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 73 | highs-o4-deviation | 1/1 | 0.640 s | 0.640 s | 541 |
| 74 | cbc-o5-shift-fairness | 1/1 | 0.667 s | 0.667 s | 124 |
| 75 | glpk-o3-overstaffing | 1/1 | 0.700 s | 0.700 s | 5,206 |
| 76 | wingopt-o4-deviation | 1/1 | 0.734 s | 0.734 s | 5,678 |
| 77 | highs-o3-overstaffing | 1/1 | 0.751 s | 0.751 s | 1,099 |
| 78 | highs-o2-preferred-pair | 1/1 | 0.781 s | 0.781 s | 1,138 |
| 79 | wingopt-o5-shift-fairness | 1/1 | 0.829 s | 0.829 s | 7,057 |
| 80 | scip-o2-preferred-pair | 1/1 | 0.861 s | 0.861 s | 928 |
| 81 | scip-o3-overstaffing | 1/1 | 0.944 s | 0.944 s | 1,266 |
| 82 | cbc-o3-overstaffing | 1/1 | 1.339 s | 1.339 s | 2,137 |
| 83 | cbc-o2-preferred-pair | 1/1 | 1.373 s | 1.373 s | 2,166 |
| 84 | wingopt-cp-c7-locked | 1/1 | 1.430 s | 1.430 s | 3,089,222 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(8/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 85 | wingopt-o2-preferred-pair | 1/1 | 1.602 s | 1.602 s | 14,527 |
| 86 | wingopt-o3-overstaffing | 1/1 | 2.227 s | 2.227 s | 17,946 |
| 87 | wingopt-cp-lower-c7-locked | 1/1 | 3.295 s | 3.295 s | 6,965,710 |
| 88 | cpsat-c1-base | 1/1 | 3.982 s | 3.982 s | - |
| 89 | cpsat-c4-forbidden-pair | 1/1 | 5.248 s | 5.248 s | - |
| 90 | cpsat-c2-consecutive | 1/1 | 5.685 s | 5.685 s | - |
| 91 | wingopt-cp-noshift-c7-locked | 1/1 | 5.853 s | 5.853 s | 9,866,709 |
| 92 | cpsat-c3-rest-days | 1/1 | 7.892 s | 7.892 s | - |
| 93 | cpsat-c7-locked | 1/1 | 14.9 s | 14.9 s | - |
| 94 | wingopt-cp-c6-work-range | 1/1 | 17.9 s | 17.9 s | 48,498,002 |
| 95 | wingopt-cp-noshift-c6-work-range | 1/1 | 18.2 s | 18.2 s | 48,498,002 |
| 96 | wingopt-cp-nolns-c6-work-range | 1/1 | 22.0 s | 22.0 s | 58,236,192 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(9/13)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 97 | wingopt-cp-lower-c6-work-range | 1/1 | 22.4 s | 22.4 s | 58,606,149 |
| 98 | cpsat-c5-rest-interval | 1/1 | 24.0 s | 24.0 s | - |
| 99 | wingopt-cp-linear-bound-c1-base | 0/1 | - | 30.0 s | - |
| 100 | wingopt-cp-linear-bound-c2-consecutive | 0/1 | - | 30.0 s | - |
| 101 | wingopt-cp-linear-bound-c3-rest-days | 0/1 | - | 30.0 s | - |
| 102 | wingopt-cp-linear-bound-c4-forbidden-pair | 0/1 | - | 30.0 s | - |
| 103 | wingopt-cp-linear-bound-c5-rest-interval | 0/1 | - | 30.0 s | - |
| 104 | wingopt-cp-cardinality-c6-work-range | 0/1 | - | 30.0 s | - |
| 105 | wingopt-cp-linear-bound-c6-work-range | 0/1 | - | 30.0 s | - |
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
| wingopt-cp-noshift-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-nolns-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-cardinality-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable | ✓最適 1 |
| glpk-c1-base | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-cardinality-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-noshift-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-nolns-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| glpk-c2-consecutive | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable | ✓最適 1 |
| glpk-c4-forbidden-pair | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| glpk-c7-locked | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk-c3-rest-days | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| glpk-c6-work-range | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| glpk-c5-rest-interval | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-lower-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable | ✓最適 1 |
| wingopt-cp-lower-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| scip-c1-base | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable | ✓最適 1 |
| highs-c1-base | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable | ✓最適 1 |
| wingopt-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| cbc-c1-base | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable | ✓最適 1 |
| glpk-o1-pattern | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-c4-forbidden-pair | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| cbc-c2-consecutive | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| cbc-c4-forbidden-pair | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| scip-c4-forbidden-pair | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| highs-c2-consecutive | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| highs-c3-rest-days | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| scip-c2-consecutive | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| cbc-c3-rest-days | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(4/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc-c7-locked | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-c5-rest-interval | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-nolns-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| cbc-c5-rest-interval | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| scip-c6-work-range | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| highs-c7-locked | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-nolns-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| cbc-c6-work-range | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| scip-c7-locked | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-c3-rest-days | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| highs-c6-work-range | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| scip-c5-rest-interval | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(5/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-cp-noshift-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-cp-lower-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-cp-noshift-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-cp-cardinality-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| wingopt-cp-cardinality-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| wingopt-cp-cardinality-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-noshift-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-lower-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| glpk-o4-deviation | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| glpk-o5-shift-fairness | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(6/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-lower-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| scip-o1-pattern | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o1-pattern | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-nolns-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| highs-o1-pattern | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o5-shift-fairness | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o4-deviation | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o5-shift-fairness | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| glpk-o2-preferred-pair | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o1-pattern | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o4-deviation | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(7/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs-o4-deviation | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o5-shift-fairness | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| glpk-o3-overstaffing | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o4-deviation | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o3-overstaffing | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| highs-o2-preferred-pair | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o5-shift-fairness | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o2-preferred-pair | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| scip-o3-overstaffing | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o3-overstaffing | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cbc-o2-preferred-pair | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(8/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-o2-preferred-pair | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-o3-overstaffing | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-lower-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cpsat-c1-base | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable | ✓最適 1 |
| cpsat-c4-forbidden-pair | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | ✓最適 1 |
| cpsat-c2-consecutive | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work | ✓最適 1 |
| wingopt-cp-noshift-c7-locked | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| cpsat-c3-rest-days | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days | ✓最適 1 |
| cpsat-c7-locked | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range+locked_assignment | ✓最適 1 |
| wingopt-cp-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| wingopt-cp-noshift-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| wingopt-cp-nolns-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(9/13)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-lower-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | ✓最適 1 |
| cpsat-c5-rest-interval | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 1 |
| wingopt-cp-linear-bound-c1-base | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c2-consecutive | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c3-rest-days | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c4-forbidden-pair | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c5-rest-interval | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | △実行可能(最適と未証明) 1 |
| wingopt-cp-cardinality-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
| wingopt-cp-linear-bound-c6-work-range | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval+monthly_work_range | △実行可能(最適と未証明) 1 |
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
| wingopt-cp-noshift-c1-base | ✓ 2.02 ms(1/1) |
| wingopt-cp-nolns-c1-base | ✓ 2.09 ms(1/1) |
| wingopt-cp-cardinality-c1-base | ✓ 2.44 ms(1/1) |
| glpk-c1-base | ✓ 2.89 ms(1/1) |
| wingopt-cp-cardinality-c2-consecutive | ✓ 3.88 ms(1/1) |
| wingopt-cp-c2-consecutive | ✓ 4.05 ms(1/1) |
| wingopt-cp-noshift-c2-consecutive | ✓ 4.24 ms(1/1) |
| wingopt-cp-nolns-c2-consecutive | ✓ 4.26 ms(1/1) |
| glpk-c2-consecutive | ✓ 4.55 ms(1/1) |
| wingopt-cp-c1-base | ✓ 5.14 ms(1/1) |
| glpk-c4-forbidden-pair | ✓ 5.43 ms(1/1) |
| glpk-c7-locked | ✓ 5.68 ms(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| glpk-c3-rest-days | ✓ 5.88 ms(1/1) |
| glpk-c6-work-range | ✓ 6.89 ms(1/1) |
| glpk-c5-rest-interval | ✓ 7.83 ms(1/1) |
| wingopt-cp-lower-c1-base | ✓ 0.014 s(1/1) |
| wingopt-cp-lower-c2-consecutive | ✓ 0.014 s(1/1) |
| scip-c1-base | ✓ 0.015 s(1/1) |
| wingopt-c7-locked | ✓ 0.020 s(1/1) |
| wingopt-c2-consecutive | ✓ 0.020 s(1/1) |
| wingopt-c1-base | ✓ 0.022 s(1/1) |
| highs-c1-base | ✓ 0.022 s(1/1) |
| wingopt-c3-rest-days | ✓ 0.023 s(1/1) |
| wingopt-c6-work-range | ✓ 0.024 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-c5-rest-interval | ✓ 0.024 s(1/1) |
| wingopt-c4-forbidden-pair | ✓ 0.029 s(1/1) |
| cbc-c1-base | ✓ 0.030 s(1/1) |
| glpk-o1-pattern | ✓ 0.033 s(1/1) |
| highs-c4-forbidden-pair | ✓ 0.036 s(1/1) |
| cbc-c2-consecutive | ✓ 0.039 s(1/1) |
| cbc-c4-forbidden-pair | ✓ 0.042 s(1/1) |
| scip-c4-forbidden-pair | ✓ 0.042 s(1/1) |
| highs-c2-consecutive | ✓ 0.042 s(1/1) |
| highs-c3-rest-days | ✓ 0.043 s(1/1) |
| scip-c2-consecutive | ✓ 0.049 s(1/1) |
| cbc-c3-rest-days | ✓ 0.051 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(4/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| cbc-c7-locked | ✓ 0.052 s(1/1) |
| highs-c5-rest-interval | ✓ 0.054 s(1/1) |
| wingopt-cp-nolns-c5-rest-interval | ✓ 0.055 s(1/1) |
| cbc-c5-rest-interval | ✓ 0.056 s(1/1) |
| scip-c6-work-range | ✓ 0.057 s(1/1) |
| highs-c7-locked | ✓ 0.060 s(1/1) |
| wingopt-cp-nolns-c4-forbidden-pair | ✓ 0.062 s(1/1) |
| cbc-c6-work-range | ✓ 0.063 s(1/1) |
| scip-c7-locked | ✓ 0.063 s(1/1) |
| scip-c3-rest-days | ✓ 0.066 s(1/1) |
| highs-c6-work-range | ✓ 0.066 s(1/1) |
| scip-c5-rest-interval | ✓ 0.069 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(5/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-c4-forbidden-pair | ✓ 0.070 s(1/1) |
| wingopt-cp-noshift-c4-forbidden-pair | ✓ 0.071 s(1/1) |
| wingopt-cp-lower-c5-rest-interval | ✓ 0.084 s(1/1) |
| wingopt-cp-c3-rest-days | ✓ 0.085 s(1/1) |
| wingopt-cp-noshift-c3-rest-days | ✓ 0.088 s(1/1) |
| wingopt-cp-cardinality-c4-forbidden-pair | ✓ 0.091 s(1/1) |
| wingopt-cp-cardinality-c3-rest-days | ✓ 0.091 s(1/1) |
| wingopt-cp-cardinality-c5-rest-interval | ✓ 0.092 s(1/1) |
| wingopt-cp-noshift-c5-rest-interval | ✓ 0.093 s(1/1) |
| wingopt-cp-lower-c4-forbidden-pair | ✓ 0.094 s(1/1) |
| glpk-o4-deviation | ✓ 0.105 s(1/1) |
| glpk-o5-shift-fairness | ✓ 0.107 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(6/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-c5-rest-interval | ✓ 0.116 s(1/1) |
| wingopt-cp-lower-c3-rest-days | ✓ 0.139 s(1/1) |
| scip-o1-pattern | ✓ 0.180 s(1/1) |
| wingopt-o1-pattern | ✓ 0.184 s(1/1) |
| wingopt-cp-nolns-c3-rest-days | ✓ 0.186 s(1/1) |
| highs-o1-pattern | ✓ 0.208 s(1/1) |
| highs-o5-shift-fairness | ✓ 0.234 s(1/1) |
| scip-o4-deviation | ✓ 0.336 s(1/1) |
| scip-o5-shift-fairness | ✓ 0.352 s(1/1) |
| glpk-o2-preferred-pair | ✓ 0.507 s(1/1) |
| cbc-o1-pattern | ✓ 0.529 s(1/1) |
| cbc-o4-deviation | ✓ 0.592 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(7/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| highs-o4-deviation | ✓ 0.640 s(1/1) |
| cbc-o5-shift-fairness | ✓ 0.667 s(1/1) |
| glpk-o3-overstaffing | ✓ 0.700 s(1/1) |
| wingopt-o4-deviation | ✓ 0.734 s(1/1) |
| highs-o3-overstaffing | ✓ 0.751 s(1/1) |
| highs-o2-preferred-pair | ✓ 0.781 s(1/1) |
| wingopt-o5-shift-fairness | ✓ 0.829 s(1/1) |
| scip-o2-preferred-pair | ✓ 0.861 s(1/1) |
| scip-o3-overstaffing | ✓ 0.944 s(1/1) |
| cbc-o3-overstaffing | ✓ 1.339 s(1/1) |
| cbc-o2-preferred-pair | ✓ 1.373 s(1/1) |
| wingopt-cp-c7-locked | ✓ 1.430 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(8/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-o2-preferred-pair | ✓ 1.602 s(1/1) |
| wingopt-o3-overstaffing | ✓ 2.227 s(1/1) |
| wingopt-cp-lower-c7-locked | ✓ 3.295 s(1/1) |
| cpsat-c1-base | ✓ 3.982 s(1/1) |
| cpsat-c4-forbidden-pair | ✓ 5.248 s(1/1) |
| cpsat-c2-consecutive | ✓ 5.685 s(1/1) |
| wingopt-cp-noshift-c7-locked | ✓ 5.853 s(1/1) |
| cpsat-c3-rest-days | ✓ 7.892 s(1/1) |
| cpsat-c7-locked | ✓ 14.9 s(1/1) |
| wingopt-cp-c6-work-range | ✓ 17.9 s(1/1) |
| wingopt-cp-noshift-c6-work-range | ✓ 18.2 s(1/1) |
| wingopt-cp-nolns-c6-work-range | ✓ 22.0 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(9/13)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 8x14 |
| --- | ---: |
| wingopt-cp-lower-c6-work-range | ✓ 22.4 s(1/1) |
| cpsat-c5-rest-interval | ✓ 24.0 s(1/1) |
| wingopt-cp-linear-bound-c1-base | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c2-consecutive | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c3-rest-days | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c4-forbidden-pair | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c5-rest-interval | △実行可能(最適と未証明) |
| wingopt-cp-cardinality-c6-work-range | △実行可能(最適と未証明) |
| wingopt-cp-linear-bound-c6-work-range | △実行可能(最適と未証明) |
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
| 実行した期間 | 2026-11-11T05:11:33+00:00 〜 2026-11-11T05:46:22+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
