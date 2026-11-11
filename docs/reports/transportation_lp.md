---
marp: true
paginate: true
title: "transportation_lp"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# transportation_lp

輸送問題(LP)で、wingopt.lp の工夫(単体法・内点法・pricing・尺度の調整・presolve)ごとの速さを、他の全ソルバーと大きさごとに比べる

## 結論

- 最も良い方式は wingopt-nopresolve(解けた数 12/12、時間の幾何平均 0.017 s)。
- wingopt の wingopt-nopresolve が最も良い方式。
- 最も大きい 300x300 で最速は wingopt-nopresolve(0.093 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:11/12 回(制約の違反 計 267 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-nopresolve | 12/12 | 0.017 s | 0.039 s | 417 |
| 2 | wingopt-largest-infeasibility | 12/12 | 0.018 s | 0.041 s | 413 |
| 3 | wingopt-noscale | 12/12 | 0.019 s | 0.043 s | 417 |
| 4 | wingopt-equilibration | 12/12 | 0.021 s | 0.044 s | 417 |
| 5 | wingopt-noparallel-rows | 12/12 | 0.021 s | 0.044 s | 417 |
| 6 | wingopt | 12/12 | 0.021 s | 0.045 s | 417 |
| 7 | wingopt-noperturbation | 12/12 | 0.021 s | 0.046 s | 417 |
| 8 | wingopt-bound-flipping | 12/12 | 0.022 s | 0.049 s | 417 |
| 9 | wingopt-harris | 12/12 | 0.022 s | 0.050 s | 417 |
| 10 | clp | 12/12 | 0.029 s | 0.051 s | 477 |
| 11 | wingopt-recompute | 12/12 | 0.025 s | 0.059 s | 417 |
| 12 | highs | 12/12 | 0.052 s | 0.106 s | 480 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | cbc | 12/12 | 0.084 s | 0.160 s | 456 |
| 14 | wingopt-ipm-rows | 12/12 | 0.067 s | 0.200 s | 17 |
| 15 | wingopt-dense-inverse | 12/12 | 0.065 s | 0.202 s | 417 |
| 16 | wingopt-ipm | 12/12 | 0.069 s | 0.205 s | 17 |
| 17 | wingopt-ipm-noparallel-rows | 12/12 | 0.066 s | 0.208 s | 17 |
| 18 | wingopt-ipm-dense | 12/12 | 0.068 s | 0.222 s | 17 |
| 19 | wingopt-ipm-path | 12/12 | 0.090 s | 0.276 s | 30 |
| 20 | glop | 12/12 | 0.091 s | 0.282 s | 1,063 |
| 21 | highs-ipm | 12/12 | 0.135 s | 0.296 s | 19 |
| 22 | wingopt-ipm-ones | 12/12 | 0.090 s | 0.298 s | 28 |
| 23 | glpk | 12/12 | 0.120 s | 0.425 s | 1,071 |
| 24 | glpk-ipm | 12/12 | 0.127 s | 0.462 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | scip | 12/12 | 0.234 s | 0.608 s | 624 |
| 26 | wingopt-primal | 12/12 | 0.147 s | 0.649 s | 7,776 |
| 27 | wingopt-primal-update | 12/12 | 0.153 s | 0.732 s | 7,776 |
| 28 | wingopt-ipm-affine | 12/12 | 0.204 s | 0.761 s | 84 |
| 29 | pdlp-tight | 12/12 | 0.480 s | 1.109 s | 1,605 |
| 30 | wingopt-primal-devex | 12/12 | 0.293 s | 1.165 s | 1,647 |
| 31 | cpsat | 12/12 | 1.232 s | 2.946 s | - |
| 32 | wingopt-primal-dantzig | 12/12 | 1.578 s | 7.083 s | 16,448 |
| 33 | pdlp | 1/12 | 0.044 s | 49.5 s | 960 |
| 34 | wingopt-cp | 0/12 | - | 60.0 s | - |
| 35 | wingopt-ls | 0/12 | - | 60.0 s | - |

---


## 問題

複数の工場から複数の店へ、需要を満たしながら輸送費が最も安くなるように運ぶ量を決める問題です。変数がすべて連続の LP(線形計画問題)で、LP ソルバーの速さを比べるのに使います。(解説:[transportation.md](../problems/transportation.md))

![解の例](transportation_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-nopresolve | wingopt | `route/wingopt` | wingopt.lp | lp.presolve=False | ✓最適 12 |
| wingopt-largest-infeasibility | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 12 |
| wingopt-noscale | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 12 |
| wingopt-equilibration | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=equilibration | ✓最適 12 |
| wingopt-noparallel-rows | wingopt | `route/wingopt` | wingopt.lp | lp.presolve.parallel_rows=False | ✓最適 12 |
| wingopt | wingopt | `route/wingopt` | wingopt.lp | 既定 | ✓最適 12 |
| wingopt-noperturbation | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_perturbation=False | ✓最適 12 |
| wingopt-bound-flipping | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 12 |
| wingopt-harris | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_ratio=harris | ✓最適 12 |
| clp | COIN-OR | `route/ortools` | clp | 既定 | ✓最適 12 |
| wingopt-recompute | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 12 |
| highs | HiGHS | `route/highspy` | highs | 既定 | ✓最適 12 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 12 |
| wingopt-ipm-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 12 |
| wingopt-dense-inverse | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✓最適 12 |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 12 |
| wingopt-ipm-noparallel-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.presolve.parallel_rows=False | ✓最適 12 |
| wingopt-ipm-dense | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 12 |
| wingopt-ipm-path | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=path_following | ✓最適 12 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 12 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 12 |
| wingopt-ipm-ones | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.starting_point=ones | ✓最適 12 |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 12 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 12 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 12 |
| wingopt-primal | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 12 |
| wingopt-primal-update | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.reduced_costs=update | ✓最適 12 |
| wingopt-ipm-affine | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=affine_scaling | ✓最適 8 ✓最適(誤差を申告) 4 |
| pdlp-tight | Google | `route/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 12 |
| wingopt-primal-devex | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=devex | ✓最適 12 |
| cpsat | Google | `route/cpsat` | cpsat | 既定 | ✓最適 12 |
| wingopt-primal-dantzig | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=dantzig | ✓最適 12 |
| pdlp | Google | `route/ortools` | pdlp | 既定 | ✗検証で違反 11 ✓最適 1 |
| wingopt-cp | wingopt | `route/wingopt` | wingopt.cp | 既定 | —非対応 12 |
| wingopt-ls | wingopt | `route/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 12 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](transportation_lp/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](transportation_lp/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](transportation_lp/scaling.svg)

---

## 詳細:反復回数

![反復回数](transportation_lp/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-nopresolve | ✓ 2.89 ms(3/3) | ✓ 6.86 ms(3/3) | ✓ 0.052 s(3/3) | ✓ 0.091 s(3/3) |
| wingopt-largest-infeasibility | ✓ 2.71 ms(3/3) | ✓ 7.41 ms(3/3) | ✓ 0.060 s(3/3) | ✓ 0.092 s(3/3) |
| wingopt-noscale | ✓ 2.78 ms(3/3) | ✓ 7.99 ms(3/3) | ✓ 0.060 s(3/3) | ✓ 0.100 s(3/3) |
| wingopt-equilibration | ✓ 3.69 ms(3/3) | ✓ 8.96 ms(3/3) | ✓ 0.059 s(3/3) | ✓ 0.104 s(3/3) |
| wingopt-noparallel-rows | ✓ 3.48 ms(3/3) | ✓ 8.26 ms(3/3) | ✓ 0.061 s(3/3) | ✓ 0.104 s(3/3) |
| wingopt | ✓ 3.58 ms(3/3) | ✓ 8.54 ms(3/3) | ✓ 0.060 s(3/3) | ✓ 0.107 s(3/3) |
| wingopt-noperturbation | ✓ 3.38 ms(3/3) | ✓ 8.78 ms(3/3) | ✓ 0.059 s(3/3) | ✓ 0.113 s(3/3) |
| wingopt-bound-flipping | ✓ 3.09 ms(3/3) | ✓ 9.21 ms(3/3) | ✓ 0.074 s(3/3) | ✓ 0.110 s(3/3) |
| wingopt-harris | ✓ 3.22 ms(3/3) | ✓ 9.03 ms(3/3) | ✓ 0.066 s(3/3) | ✓ 0.117 s(3/3) |
| clp | ✓ 6.22 ms(3/3) | ✓ 0.015 s(3/3) | ✓ 0.063 s(3/3) | ✓ 0.121 s(3/3) |
| wingopt-recompute | ✓ 3.77 ms(3/3) | ✓ 9.68 ms(3/3) | ✓ 0.073 s(3/3) | ✓ 0.147 s(3/3) |
| highs | ✓ 8.77 ms(3/3) | ✓ 0.024 s(3/3) | ✓ 0.131 s(3/3) | ✓ 0.260 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| cbc | ✓ 0.015 s(3/3) | ✓ 0.046 s(3/3) | ✓ 0.179 s(3/3) | ✓ 0.402 s(3/3) |
| wingopt-ipm-rows | ✓ 5.97 ms(3/3) | ✓ 0.033 s(3/3) | ✓ 0.176 s(3/3) | ✓ 0.592 s(3/3) |
| wingopt-dense-inverse | ✓ 5.57 ms(3/3) | ✓ 0.027 s(3/3) | ✓ 0.213 s(3/3) | ✓ 0.572 s(3/3) |
| wingopt-ipm | ✓ 6.72 ms(3/3) | ✓ 0.031 s(3/3) | ✓ 0.176 s(3/3) | ✓ 0.610 s(3/3) |
| wingopt-ipm-noparallel-rows | ✓ 5.72 ms(3/3) | ✓ 0.030 s(3/3) | ✓ 0.174 s(3/3) | ✓ 0.630 s(3/3) |
| wingopt-ipm-dense | ✓ 4.78 ms(3/3) | ✓ 0.037 s(3/3) | ✓ 0.183 s(3/3) | ✓ 0.671 s(3/3) |
| wingopt-ipm-path | ✓ 8.02 ms(3/3) | ✓ 0.039 s(3/3) | ✓ 0.256 s(3/3) | ✓ 0.811 s(3/3) |
| glop | ✓ 8.85 ms(3/3) | ✓ 0.036 s(3/3) | ✓ 0.249 s(3/3) | ✓ 0.852 s(3/3) |
| highs-ipm | ✓ 0.019 s(3/3) | ✓ 0.069 s(3/3) | ✓ 0.342 s(3/3) | ✓ 0.769 s(3/3) |
| wingopt-ipm-ones | ✓ 6.89 ms(3/3) | ✓ 0.039 s(3/3) | ✓ 0.273 s(3/3) | ✓ 0.893 s(3/3) |
| glpk | ✓ 8.36 ms(3/3) | ✓ 0.050 s(3/3) | ✓ 0.387 s(3/3) | ✓ 1.301 s(3/3) |
| glpk-ipm | ✓ 8.88 ms(3/3) | ✓ 0.047 s(3/3) | ✓ 0.441 s(3/3) | ✓ 1.401 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| scip | ✓ 0.028 s(3/3) | ✓ 0.097 s(3/3) | ✓ 0.628 s(3/3) | ✓ 1.763 s(3/3) |
| wingopt-primal | ✓ 7.53 ms(3/3) | ✓ 0.055 s(3/3) | ✓ 0.528 s(3/3) | ✓ 2.137 s(3/3) |
| wingopt-primal-update | ✓ 7.42 ms(3/3) | ✓ 0.051 s(3/3) | ✓ 0.600 s(3/3) | ✓ 2.406 s(3/3) |
| wingopt-ipm-affine | ✓ 0.012 s(3/3) | ✓ 0.090 s(3/3) | ✓ 0.664 s(3/3) | ✓ 2.353 s(3/3) |
| pdlp-tight | ✓ 0.058 s(3/3) | ✓ 0.221 s(3/3) | ✓ 1.425 s(3/3) | ✓ 2.918 s(3/3) |
| wingopt-primal-devex | ✓ 0.014 s(3/3) | ✓ 0.128 s(3/3) | ✓ 1.036 s(3/3) | ✓ 3.876 s(3/3) |
| cpsat | ✓ 0.146 s(3/3) | ✓ 0.494 s(3/3) | ✓ 3.400 s(3/3) | ✓ 9.398 s(3/3) |
| wingopt-primal-dantzig | ✓ 0.043 s(3/3) | ✓ 0.543 s(3/3) | ✓ 7.176 s(3/3) | ✓ 36.8 s(3/3) |
| pdlp | △ 0.044 s(1/3) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |
| wingopt-cp | —非対応 | —非対応 | —非対応 | —非対応 |
| wingopt-ls | —非対応 | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:正しさの食い違い
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- pdlp | 50x50 | seed 0:制約の違反 5 件、目的値の食い違い 0 件
- pdlp | 50x50 | seed 2:制約の違反 25 件、目的値の食い違い 0 件
- pdlp | 100x100 | seed 0:制約の違反 13 件、目的値の食い違い 0 件
- pdlp | 100x100 | seed 1:制約の違反 18 件、目的値の食い違い 0 件
- pdlp | 100x100 | seed 2:制約の違反 23 件、目的値の食い違い 0 件
- pdlp | 200x200 | seed 0:制約の違反 1 件、目的値の食い違い 0 件
- pdlp | 200x200 | seed 1:制約の違反 44 件、目的値の食い違い 0 件
- pdlp | 200x200 | seed 2:制約の違反 22 件、目的値の食い違い 0 件
- pdlp | 300x300 | seed 0:制約の違反 46 件、目的値の食い違い 0 件
- pdlp | 300x300 | seed 1:制約の違反 29 件、目的値の食い違い 0 件
- pdlp | 300x300 | seed 2:制約の違反 41 件、目的値の食い違い 0 件

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | transportation |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1, 2(繰り返し 1 回) |
| インスタンス | 50x50・100x100・200x200・300x300 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T05:46:30+00:00 〜 2026-11-11T06:16:39+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
