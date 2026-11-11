---
marp: true
paginate: true
title: "generalized_assignment_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# generalized_assignment_mip

一般化割当問題(0-1 だけの MIP。型 D)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は cpsat(解けた数 6/6、時間の幾何平均 0.683 s)。
- wingopt で最も良いのは wingopt-mircuts(解けた数 6/6、シフト付きの時間で cpsat の 1.0 倍)。
- 最も大きい 5x25 で最速は wingopt-mircuts(1.703 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cpsat | 6/6 | 0.683 s | 0.907 s | - |
| 2 | wingopt-mircuts | 6/6 | 0.737 s | 0.937 s | 41,539 |
| 3 | scip | 6/6 | 0.980 s | 1.278 s | 8,600 |
| 4 | wingopt-first | 6/6 | 1.672 s | 2.309 s | 87,655 |
| 5 | highs | 6/6 | 2.023 s | 2.375 s | 28,093 |
| 6 | wingopt-covercuts | 6/6 | 2.253 s | 4.460 s | 224,462 |
| 7 | wingopt-norins | 6/6 | 2.221 s | 4.475 s | 208,803 |
| 8 | wingopt-covercuts-nolifting | 6/6 | 2.360 s | 4.522 s | 224,824 |
| 9 | wingopt-nomircuts | 6/6 | 2.272 s | 4.693 s | 224,373 |
| 10 | wingopt-nodivebacktracking | 6/6 | 2.341 s | 4.712 s | 223,797 |
| 11 | wingopt-nosymmetry | 6/6 | 2.412 s | 4.754 s | 224,373 |
| 12 | wingopt-nofixpropagate | 6/6 | 2.323 s | 4.774 s | 224,352 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | glpk | 6/6 | 1.610 s | 4.848 s | 77,811 |
| 14 | wingopt-noexactlyone | 6/6 | 2.393 s | 4.922 s | 224,373 |
| 15 | wingopt | 6/6 | 2.484 s | 4.988 s | 224,373 |
| 16 | wingopt-norounding | 6/6 | 2.816 s | 5.049 s | 224,373 |
| 17 | cbc | 6/6 | 3.565 s | 5.904 s | 147,872 |
| 18 | wingopt-nointegrality | 6/6 | 3.515 s | 7.236 s | 271,769 |
| 19 | wingopt-pseudocost | 6/6 | 3.660 s | 8.004 s | 309,125 |
| 20 | wingopt-depth-first | 6/6 | 6.337 s | 10.9 s | 853,076 |
| 21 | wingopt-nowarm | 6/6 | 8.931 s | 13.9 s | 2,353,902 |
| 22 | wingopt-nopropagation | 6/6 | 10.4 s | 16.3 s | 757,973 |
| 23 | wingopt-most-fractional | 3/6 | 2.500 s | 26.8 s | 280,907 |
| 24 | wingopt-cp | 2/6 | 2.557 s | 29.6 s | 4,425,884 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 26 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 27 | glop | 0/6 | - | 60.0 s | - |
| 28 | pdlp | 0/6 | - | 60.0 s | - |
| 29 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

仕事のそれぞれを、容量のある担当のちょうど 1 人に割り当てて、費用の合計を最小にする問題です。担当によって、同じ仕事でも費用と使う資源(時間)が違います。割り当ての等式と容量の不等式が組み合わさるため、上下限の伝播と、実行可能な割り当てを早く見つける工夫が効きます。(解説:[generalized_assignment.md](../problems/generalized_assignment.md))

![解の例](generalized_assignment_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cpsat | Google | `assignment/cpsat` | cpsat | 既定 | ✓最適 6 |
| wingopt-mircuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.mir_cuts=on | ✓最適 6 |
| scip | SCIP | `assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| wingopt-first | wingopt | `assignment/wingopt` | wingopt.mip | mip.branching=first | ✓最適 6 |
| highs | HiGHS | `assignment/highspy` | highs | 既定 | ✓最適 6 |
| wingopt-covercuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.cover_cuts=True | ✓最適 6 |
| wingopt-norins | wingopt | `assignment/wingopt` | wingopt.mip | mip.rins=False | ✓最適 6 |
| wingopt-covercuts-nolifting | wingopt | `assignment/wingopt` | wingopt.mip | mip.cover_cuts=True, mip.cover_lifting=False | ✓最適 6 |
| wingopt-nomircuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.mir_cuts=off | ✓最適 6 |
| wingopt-nodivebacktracking | wingopt | `assignment/wingopt` | wingopt.mip | mip.dive_backtracking=False | ✓最適 6 |
| wingopt-nosymmetry | wingopt | `assignment/wingopt` | wingopt.mip | mip.symmetry=False | ✓最適 6 |
| wingopt-nofixpropagate | wingopt | `assignment/wingopt` | wingopt.mip | mip.fix_propagate=False | ✓最適 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `assignment/glpk` | glpk | 既定 | ✓最適 6 |
| wingopt-noexactlyone | wingopt | `assignment/wingopt` | wingopt.mip | mip.exactly_one=False | ✓最適 6 |
| wingopt | wingopt | `assignment/wingopt` | wingopt.mip | 既定 | ✓最適 6 |
| wingopt-norounding | wingopt | `assignment/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 6 |
| cbc | COIN-OR | `assignment/pulp` | cbc | 既定 | ✓最適 6 |
| wingopt-nointegrality | wingopt | `assignment/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 6 |
| wingopt-pseudocost | wingopt | `assignment/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 6 |
| wingopt-depth-first | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 6 |
| wingopt-nowarm | wingopt | `assignment/wingopt` | wingopt.mip | mip.warm_start=False | ✓最適 6 |
| wingopt-nopropagation | wingopt | `assignment/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 6 |
| wingopt-most-fractional | wingopt | `assignment/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 3 △実行可能(最適と未証明) 3 |
| wingopt-cp | wingopt | `assignment/wingopt` | wingopt.cp | 既定 | △実行可能(最適と未証明) 4 ✓最適 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-lp | wingopt | `assignment/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| wingopt-ls | wingopt | `assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 6 |
| glop | Google | `assignment/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `assignment/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `assignment/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](generalized_assignment_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](generalized_assignment_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](generalized_assignment_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](generalized_assignment_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](generalized_assignment_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 5x15 | 5x20 | 5x25 |
| --- | ---: | ---: | ---: |
| cpsat | ✓ 0.263 s(2/2) | ✓ 0.670 s(2/2) | ✓ 1.808 s(2/2) |
| wingopt-mircuts | ✓ 0.299 s(2/2) | ✓ 0.793 s(2/2) | ✓ 1.681 s(2/2) |
| scip | ✓ 0.491 s(2/2) | ✓ 1.126 s(2/2) | ✓ 1.699 s(2/2) |
| wingopt-first | ✓ 0.524 s(2/2) | ✓ 2.475 s(2/2) | ✓ 3.606 s(2/2) |
| highs | ✓ 0.923 s(2/2) | ✓ 2.297 s(2/2) | ✓ 3.906 s(2/2) |
| wingopt-covercuts | ✓ 0.289 s(2/2) | ✓ 4.116 s(2/2) | ✓ 9.598 s(2/2) |
| wingopt-norins | ✓ 0.229 s(2/2) | ✓ 5.244 s(2/2) | ✓ 9.128 s(2/2) |
| wingopt-covercuts-nolifting | ✓ 0.325 s(2/2) | ✓ 4.288 s(2/2) | ✓ 9.425 s(2/2) |
| wingopt-nomircuts | ✓ 0.219 s(2/2) | ✓ 5.552 s(2/2) | ✓ 9.630 s(2/2) |
| wingopt-nodivebacktracking | ✓ 0.239 s(2/2) | ✓ 5.553 s(2/2) | ✓ 9.658 s(2/2) |
| wingopt-nosymmetry | ✓ 0.257 s(2/2) | ✓ 5.630 s(2/2) | ✓ 9.702 s(2/2) |
| wingopt-nofixpropagate | ✓ 0.223 s(2/2) | ✓ 5.823 s(2/2) | ✓ 9.653 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 5x15 | 5x20 | 5x25 |
| --- | ---: | ---: | ---: |
| glpk | ✓ 0.172 s(2/2) | ✓ 3.707 s(2/2) | ✓ 6.562 s(2/2) |
| wingopt-noexactlyone | ✓ 0.232 s(2/2) | ✓ 5.946 s(2/2) | ✓ 9.920 s(2/2) |
| wingopt | ✓ 0.241 s(2/2) | ✓ 6.567 s(2/2) | ✓ 9.697 s(2/2) |
| wingopt-norounding | ✓ 0.353 s(2/2) | ✓ 6.517 s(2/2) | ✓ 9.716 s(2/2) |
| cbc | ✓ 0.782 s(2/2) | ✓ 3.744 s(2/2) | ✓ 15.5 s(2/2) |
| wingopt-nointegrality | ✓ 0.313 s(2/2) | ✓ 9.129 s(2/2) | ✓ 15.2 s(2/2) |
| wingopt-pseudocost | ✓ 0.266 s(2/2) | ✓ 11.4 s(2/2) | ✓ 16.2 s(2/2) |
| wingopt-depth-first | ✓ 0.804 s(2/2) | ✓ 11.5 s(2/2) | ✓ 27.5 s(2/2) |
| wingopt-nowarm | ✓ 1.195 s(2/2) | ✓ 20.5 s(2/2) | ✓ 29.1 s(2/2) |
| wingopt-nopropagation | ✓ 1.248 s(2/2) | ✓ 30.9 s(2/2) | ✓ 28.8 s(2/2) |
| wingopt-most-fractional | ✓ 0.533 s(2/2) | △実行可能(最適と未証明) | △ 54.9 s(1/2) |
| wingopt-cp | ✓ 2.557 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 5x15 | 5x20 | 5x25 |
| --- | ---: | ---: | ---: |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | generalized_assignment |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 5x15・5x20・5x25 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-10T23:57:50+00:00 〜 2026-11-11T00:35:29+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
