---
marp: true
paginate: true
title: "bin_packing_solvers"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# bin_packing_solvers

箱詰め問題(箱の数 → 最大の積載量の辞書式)で、全ソルバーを大きさごとに比べる

## 結論

- 最も良い方式は cbc(解けた数 6/6、時間の幾何平均 0.094 s)。
- wingopt で最も良いのは wingopt-mircuts(解けた数 6/6、シフト付きの時間で cbc の 1.5 倍)。
- 最も大きい items14 で最速は cbc(0.331 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cbc | 6/6 | 0.094 s | 0.160 s | 995 |
| 2 | cpsat | 6/6 | 0.055 s | 0.173 s | - |
| 3 | highs | 6/6 | 0.119 s | 0.190 s | 933 |
| 4 | wingopt-mircuts | 6/6 | 0.052 s | 0.240 s | 8,279 |
| 5 | wingopt-covercuts-nolifting | 6/6 | 0.054 s | 0.318 s | 11,053 |
| 6 | wingopt-covercuts | 6/6 | 0.055 s | 0.354 s | 11,047 |
| 7 | wingopt-nointegrality | 6/6 | 0.066 s | 0.368 s | 12,095 |
| 8 | wingopt-bound-flipping | 6/6 | 0.061 s | 0.429 s | 13,864 |
| 9 | wingopt-norins | 6/6 | 0.057 s | 0.531 s | 18,380 |
| 10 | wingopt-nofixpropagate | 6/6 | 0.059 s | 0.553 s | 19,753 |
| 11 | wingopt-nomircuts | 6/6 | 0.071 s | 0.558 s | 19,747 |
| 12 | wingopt-nodivebacktracking | 6/6 | 0.063 s | 0.560 s | 19,714 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-noexactlyone | 6/6 | 0.059 s | 0.587 s | 19,747 |
| 14 | wingopt | 6/6 | 0.064 s | 0.588 s | 19,747 |
| 15 | scip | 6/6 | 0.068 s | 0.750 s | 10,893 |
| 16 | wingopt-nopropagation | 6/6 | 0.123 s | 1.851 s | 104,573 |
| 17 | glpk | 5/6 | 0.038 s | 3.479 s | 31,904 |
| 18 | wingopt-nosymmetry | 4/6 | 0.019 s | 4.452 s | 1,457 |
| 19 | wingopt-lp | 0/6 | - | 20.0 s | - |
| 20 | wingopt-cp | 0/6 | - | 20.0 s | - |
| 21 | wingopt-ls | 0/6 | - | 20.0 s | - |
| 22 | glop | 0/6 | - | 20.0 s | - |
| 23 | pdlp | 0/6 | - | 20.0 s | - |
| 24 | clp | 0/6 | - | 20.0 s | - |

---


## 問題

大きさの違う品物を、同じ容量の箱にできるだけ少ない数で詰める問題です。(解説:[bin_packing.md](../problems/bin_packing.md))

![解の例](bin_packing_solvers/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc | COIN-OR | `assignment/pulp` | cbc | 既定 | ✓最適 6 |
| cpsat | Google | `assignment/cpsat` | cpsat | 既定 | ✓最適 6 |
| highs | HiGHS | `assignment/highspy` | highs | 既定 | ✓最適 6 |
| wingopt-mircuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.mir_cuts=on | ✓最適 6 |
| wingopt-covercuts-nolifting | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.cover_cuts=True, mip.cover_lifting=False | ✓最適 6 |
| wingopt-covercuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.cover_cuts=True | ✓最適 6 |
| wingopt-nointegrality | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.objective_integrality=False | ✓最適 6 |
| wingopt-bound-flipping | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, lp.simplex.dual_ratio=bound_flipping | ✓最適 6 |
| wingopt-norins | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.rins=False | ✓最適 6 |
| wingopt-nofixpropagate | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.fix_propagate=False | ✓最適 6 |
| wingopt-nomircuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.mir_cuts=off | ✓最適 6 |
| wingopt-nodivebacktracking | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.dive_backtracking=False | ✓最適 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-noexactlyone | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.exactly_one=False | ✓最適 6 |
| wingopt | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first | ✓最適 6 |
| scip | SCIP | `assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| wingopt-nopropagation | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.propagation=False | ✓最適 6 |
| glpk | GLPK | `assignment/glpk` | glpk | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nosymmetry | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.symmetry=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-lp | wingopt | `assignment/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| wingopt-cp | wingopt | `assignment/wingopt` | wingopt.cp | 既定 | —非対応 6 |
| wingopt-ls | wingopt | `assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 6 |
| glop | Google | `assignment/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `assignment/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `assignment/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](bin_packing_solvers/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](bin_packing_solvers/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](bin_packing_solvers/scaling.svg)

---

## 詳細:反復回数

![反復回数](bin_packing_solvers/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | items6 | items10 | items14 |
| --- | ---: | ---: | ---: |
| cbc | ✓ 0.027 s(2/2) | ✓ 0.092 s(2/2) | ✓ 0.329 s(2/2) |
| cpsat | ✓ 0.015 s(2/2) | ✓ 0.028 s(2/2) | ✓ 0.387 s(2/2) |
| highs | ✓ 0.044 s(2/2) | ✓ 0.091 s(2/2) | ✓ 0.429 s(2/2) |
| wingopt-mircuts | ✓ 7.48 ms(2/2) | ✓ 0.032 s(2/2) | ✓ 0.596 s(2/2) |
| wingopt-covercuts-nolifting | ✓ 7.15 ms(2/2) | ✓ 0.027 s(2/2) | ✓ 0.829 s(2/2) |
| wingopt-covercuts | ✓ 6.16 ms(2/2) | ✓ 0.028 s(2/2) | ✓ 0.966 s(2/2) |
| wingopt-nointegrality | ✓ 8.29 ms(2/2) | ✓ 0.038 s(2/2) | ✓ 0.901 s(2/2) |
| wingopt-bound-flipping | ✓ 9.85 ms(2/2) | ✓ 0.022 s(2/2) | ✓ 1.047 s(2/2) |
| wingopt-norins | ✓ 5.31 ms(2/2) | ✓ 0.026 s(2/2) | ✓ 1.317 s(2/2) |
| wingopt-nofixpropagate | ✓ 5.74 ms(2/2) | ✓ 0.027 s(2/2) | ✓ 1.301 s(2/2) |
| wingopt-nomircuts | ✓ 7.47 ms(2/2) | ✓ 0.037 s(2/2) | ✓ 1.280 s(2/2) |
| wingopt-nodivebacktracking | ✓ 6.65 ms(2/2) | ✓ 0.028 s(2/2) | ✓ 1.350 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | items6 | items10 | items14 |
| --- | ---: | ---: | ---: |
| wingopt-noexactlyone | ✓ 5.60 ms(2/2) | ✓ 0.028 s(2/2) | ✓ 1.328 s(2/2) |
| wingopt | ✓ 7.21 ms(2/2) | ✓ 0.028 s(2/2) | ✓ 1.338 s(2/2) |
| scip | ✓ 0.018 s(2/2) | ✓ 0.018 s(2/2) | ✓ 0.921 s(2/2) |
| wingopt-nopropagation | ✓ 7.23 ms(2/2) | ✓ 0.039 s(2/2) | ✓ 6.532 s(2/2) |
| glpk | ✓ 2.16 ms(2/2) | ✓ 0.042 s(2/2) | △ 9.818 s(1/2) |
| wingopt-nosymmetry | ✓ 9.61 ms(2/2) | ✓ 0.037 s(2/2) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| wingopt-cp | —非対応 | —非対応 | —非対応 |
| wingopt-ls | —非対応 | —非対応 | —非対応 |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | bin_packing |
| 時間制限 | 20.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | items6・items10・items14 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T02:52:55+00:00 〜 2026-11-11T03:03:27+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
