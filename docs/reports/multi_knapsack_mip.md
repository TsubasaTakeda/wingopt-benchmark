---
marp: true
paginate: true
title: "multi_knapsack_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# multi_knapsack_mip

多次元ナップサック問題(0-1 だけの MIP)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は cbc(解けた数 6/6、時間の幾何平均 3.235 s)。
- wingopt で最も良いのは wingopt-norins(解けた数 5/6、シフト付きの時間で cbc の 1.6 倍)。
- 最も大きい 100x10 で最速は scip(29.4 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cbc | 6/6 | 3.235 s | 7.959 s | 419,526 |
| 2 | scip | 5/6 | 3.778 s | 11.8 s | 66,907 |
| 3 | cpsat | 5/6 | 2.371 s | 12.1 s | - |
| 4 | wingopt-norins | 5/6 | 2.191 s | 12.7 s | 415,867 |
| 5 | glpk | 4/6 | 0.325 s | 10.9 s | 30,500 |
| 6 | wingopt-nopropagation | 4/6 | 1.039 s | 13.1 s | 197,160 |
| 7 | wingopt-noexactlyone | 4/6 | 1.057 s | 13.3 s | 193,100 |
| 8 | wingopt-nodivebacktracking | 4/6 | 1.077 s | 13.3 s | 191,631 |
| 9 | wingopt-nosymmetry | 4/6 | 1.160 s | 13.3 s | 193,100 |
| 10 | wingopt-nofixpropagate | 4/6 | 1.069 s | 13.4 s | 193,100 |
| 11 | wingopt | 4/6 | 1.090 s | 13.4 s | 193,100 |
| 12 | wingopt-nointegrality | 4/6 | 1.202 s | 13.4 s | 196,425 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-nomircuts | 4/6 | 1.101 s | 13.5 s | 193,100 |
| 14 | wingopt-norounding | 4/6 | 1.121 s | 13.6 s | 193,081 |
| 15 | wingopt-depth-first | 4/6 | 1.465 s | 13.8 s | 271,220 |
| 16 | wingopt-pseudocost | 4/6 | 1.249 s | 13.8 s | 201,915 |
| 17 | wingopt-covercuts-nolifting | 4/6 | 1.340 s | 14.3 s | 205,214 |
| 18 | wingopt-covercuts | 4/6 | 1.350 s | 14.5 s | 205,214 |
| 19 | wingopt-mircuts | 4/6 | 1.697 s | 15.1 s | 200,278 |
| 20 | highs | 4/6 | 4.932 s | 18.2 s | 66,106 |
| 21 | wingopt-most-fractional | 4/6 | 2.006 s | 18.5 s | 297,284 |
| 22 | wingopt-nowarm | 4/6 | 4.092 s | 21.0 s | 2,539,147 |
| 23 | wingopt-first | 4/6 | 3.574 s | 21.7 s | 538,942 |
| 24 | wingopt-lp | 0/6 | - | 60.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-cp | 0/6 | - | 60.0 s | - |
| 26 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 27 | glop | 0/6 | - | 60.0 s | - |
| 28 | pdlp | 0/6 | - | 60.0 s | - |
| 29 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

価値のある品物の中から、いくつかの資源(予算・人手・重さなど)の上限を全て守って、価値の合計が最大になる組み合わせを選ぶ問題です。変数は「選ぶか選ばないか」の 0-1 だけで、MIP の基本の工夫(被覆の切除平面・分枝の選び方・丸め)の効き方がよく見えます。(解説:[multi_knapsack.md](../problems/multi_knapsack.md))

![解の例](multi_knapsack_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc | COIN-OR | `binary/pulp` | cbc | 既定 | ✓最適 6 |
| scip | SCIP | `binary/pyscipopt` | scip | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| cpsat | Google | `binary/cpsat` | cpsat | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-norins | wingopt | `binary/wingopt` | wingopt.mip | mip.rins=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| glpk | GLPK | `binary/glpk` | glpk | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nopropagation | wingopt | `binary/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-noexactlyone | wingopt | `binary/wingopt` | wingopt.mip | mip.exactly_one=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nodivebacktracking | wingopt | `binary/wingopt` | wingopt.mip | mip.dive_backtracking=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nosymmetry | wingopt | `binary/wingopt` | wingopt.mip | mip.symmetry=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nofixpropagate | wingopt | `binary/wingopt` | wingopt.mip | mip.fix_propagate=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt | wingopt | `binary/wingopt` | wingopt.mip | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nointegrality | wingopt | `binary/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 4 △実行可能(最適と未証明) 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-nomircuts | wingopt | `binary/wingopt` | wingopt.mip | mip.mir_cuts=off | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-norounding | wingopt | `binary/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-depth-first | wingopt | `binary/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-pseudocost | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-covercuts-nolifting | wingopt | `binary/wingopt` | wingopt.mip | mip.cover_cuts=True, mip.cover_lifting=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-covercuts | wingopt | `binary/wingopt` | wingopt.mip | mip.cover_cuts=True | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-mircuts | wingopt | `binary/wingopt` | wingopt.mip | mip.mir_cuts=on | ✓最適 4 △実行可能(最適と未証明) 2 |
| highs | HiGHS | `binary/highspy` | highs | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-most-fractional | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nowarm | wingopt | `binary/wingopt` | wingopt.mip | mip.warm_start=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-first | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=first | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-lp | wingopt | `binary/wingopt` | wingopt.lp | 既定 | —非対応 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp | wingopt | `binary/wingopt` | wingopt.cp | 既定 | △実行可能(最適と未証明) 6 |
| wingopt-ls | wingopt | `binary/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 6 |
| glop | Google | `binary/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `binary/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `binary/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](multi_knapsack_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](multi_knapsack_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](multi_knapsack_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](multi_knapsack_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](multi_knapsack_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x5 | 100x5 | 100x10 |
| --- | ---: | ---: | ---: |
| cbc | ✓ 0.261 s(2/2) | ✓ 4.756 s(2/2) | ✓ 27.3 s(2/2) |
| scip | ✓ 0.603 s(2/2) | ✓ 8.483 s(2/2) | △ 29.4 s(1/2) |
| cpsat | ✓ 0.209 s(2/2) | ✓ 5.582 s(2/2) | △ 55.1 s(1/2) |
| wingopt-norins | ✓ 0.142 s(2/2) | ✓ 6.533 s(2/2) | △ 58.7 s(1/2) |
| glpk | ✓ 0.040 s(2/2) | ✓ 2.622 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nopropagation | ✓ 0.148 s(2/2) | ✓ 7.278 s(2/2) | △実行可能(最適と未証明) |
| wingopt-noexactlyone | ✓ 0.150 s(2/2) | ✓ 7.455 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nodivebacktracking | ✓ 0.152 s(2/2) | ✓ 7.624 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nosymmetry | ✓ 0.177 s(2/2) | ✓ 7.611 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nofixpropagate | ✓ 0.149 s(2/2) | ✓ 7.691 s(2/2) | △実行可能(最適と未証明) |
| wingopt | ✓ 0.154 s(2/2) | ✓ 7.725 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nointegrality | ✓ 0.185 s(2/2) | ✓ 7.803 s(2/2) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x5 | 100x5 | 100x10 |
| --- | ---: | ---: | ---: |
| wingopt-nomircuts | ✓ 0.153 s(2/2) | ✓ 7.916 s(2/2) | △実行可能(最適と未証明) |
| wingopt-norounding | ✓ 0.152 s(2/2) | ✓ 8.278 s(2/2) | △実行可能(最適と未証明) |
| wingopt-depth-first | ✓ 0.245 s(2/2) | ✓ 8.753 s(2/2) | △実行可能(最適と未証明) |
| wingopt-pseudocost | ✓ 0.184 s(2/2) | ✓ 8.488 s(2/2) | △実行可能(最適と未証明) |
| wingopt-covercuts-nolifting | ✓ 0.181 s(2/2) | ✓ 9.935 s(2/2) | △実行可能(最適と未証明) |
| wingopt-covercuts | ✓ 0.174 s(2/2) | ✓ 10.5 s(2/2) | △実行可能(最適と未証明) |
| wingopt-mircuts | ✓ 0.243 s(2/2) | ✓ 11.8 s(2/2) | △実行可能(最適と未証明) |
| highs | ✓ 1.355 s(2/2) | ✓ 18.0 s(2/2) | △実行可能(最適と未証明) |
| wingopt-most-fractional | ✓ 0.194 s(2/2) | ✓ 20.8 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nowarm | ✓ 0.553 s(2/2) | ✓ 30.3 s(2/2) | △実行可能(最適と未証明) |
| wingopt-first | ✓ 0.385 s(2/2) | ✓ 33.2 s(2/2) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x5 | 100x5 | 100x10 |
| --- | ---: | ---: | ---: |
| wingopt-cp | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | multi_knapsack |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 50x5・100x5・100x10 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-10T21:34:16+00:00 〜 2026-11-10T22:47:00+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
