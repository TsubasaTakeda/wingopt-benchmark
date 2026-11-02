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
- 最も大きい 300x300 で最速は wingopt-nopresolve(0.081 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:11/12 回(制約の違反 計 267 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-nopresolve | 12/12 | 0.017 s | 0.035 s | 417 |
| 2 | wingopt-noscale | 12/12 | 0.018 s | 0.040 s | 417 |
| 3 | wingopt-noparallel-rows | 12/12 | 0.021 s | 0.041 s | 417 |
| 4 | wingopt-equilibration | 12/12 | 0.020 s | 0.042 s | 417 |
| 5 | wingopt-bound-flipping | 12/12 | 0.020 s | 0.042 s | 417 |
| 6 | wingopt | 12/12 | 0.019 s | 0.042 s | 417 |
| 7 | wingopt-largest-infeasibility | 12/12 | 0.021 s | 0.045 s | 413 |
| 8 | clp | 12/12 | 0.023 s | 0.047 s | 477 |
| 9 | wingopt-recompute | 12/12 | 0.025 s | 0.050 s | 417 |
| 10 | highs | 12/12 | 0.050 s | 0.099 s | 480 |
| 11 | cbc | 12/12 | 0.080 s | 0.149 s | 456 |
| 12 | wingopt-ipm-rows | 12/12 | 0.070 s | 0.185 s | 17 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm-noparallel-rows | 12/12 | 0.066 s | 0.187 s | 17 |
| 14 | wingopt-ipm | 12/12 | 0.065 s | 0.190 s | 17 |
| 15 | wingopt-dense-inverse | 12/12 | 0.061 s | 0.196 s | 417 |
| 16 | wingopt-ipm-dense | 12/12 | 0.068 s | 0.201 s | 17 |
| 17 | wingopt-ipm-path | 12/12 | 0.084 s | 0.251 s | 30 |
| 18 | glop | 12/12 | 0.085 s | 0.256 s | 1,063 |
| 19 | wingopt-ipm-ones | 12/12 | 0.100 s | 0.262 s | 28 |
| 20 | highs-ipm | 12/12 | 0.135 s | 0.278 s | 19 |
| 21 | glpk | 12/12 | 0.111 s | 0.387 s | 1,071 |
| 22 | glpk-ipm | 12/12 | 0.112 s | 0.408 s | - |
| 23 | scip | 12/12 | 0.220 s | 0.571 s | 624 |
| 24 | wingopt-primal-update | 12/12 | 0.151 s | 0.625 s | 7,776 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-primal | 12/12 | 0.168 s | 0.661 s | 7,776 |
| 26 | wingopt-ipm-affine | 12/12 | 0.212 s | 0.749 s | 84 |
| 27 | pdlp-tight | 12/12 | 0.453 s | 1.017 s | 1,605 |
| 28 | wingopt-primal-devex | 12/12 | 0.303 s | 1.115 s | 1,647 |
| 29 | cpsat | 12/12 | 1.198 s | 2.729 s | - |
| 30 | wingopt-primal-dantzig | 12/12 | 1.541 s | 6.784 s | 16,448 |
| 31 | pdlp | 1/12 | 0.054 s | 49.5 s | 960 |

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
| wingopt-noscale | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 12 |
| wingopt-noparallel-rows | wingopt | `route/wingopt` | wingopt.lp | lp.presolve.parallel_rows=False | ✓最適 12 |
| wingopt-equilibration | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=equilibration | ✓最適 12 |
| wingopt-bound-flipping | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 12 |
| wingopt | wingopt | `route/wingopt` | wingopt.lp | 既定 | ✓最適 12 |
| wingopt-largest-infeasibility | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 12 |
| clp | COIN-OR | `route/ortools` | clp | 既定 | ✓最適 12 |
| wingopt-recompute | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 12 |
| highs | HiGHS | `route/highspy` | highs | 既定 | ✓最適 12 |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 12 |
| wingopt-ipm-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 12 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-ipm-noparallel-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.presolve.parallel_rows=False | ✓最適 12 |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 12 |
| wingopt-dense-inverse | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✓最適 12 |
| wingopt-ipm-dense | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 12 |
| wingopt-ipm-path | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=path_following | ✓最適 12 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 12 |
| wingopt-ipm-ones | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.starting_point=ones | ✓最適 12 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 12 |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 12 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 12 |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 12 |
| wingopt-primal-update | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.reduced_costs=update | ✓最適 12 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-primal | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 12 |
| wingopt-ipm-affine | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=affine_scaling | ✓最適 8 ✓最適(誤差を申告) 4 |
| pdlp-tight | Google | `route/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 12 |
| wingopt-primal-devex | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=devex | ✓最適 12 |
| cpsat | Google | `route/cpsat` | cpsat | 既定 | ✓最適 12 |
| wingopt-primal-dantzig | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=dantzig | ✓最適 12 |
| pdlp | Google | `route/ortools` | pdlp | 既定 | ✗検証で違反 11 ✓最適 1 |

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
| wingopt-nopresolve | ✓ 2.82 ms(3/3) | ✓ 6.98 ms(3/3) | ✓ 0.050 s(3/3) | ✓ 0.079 s(3/3) |
| wingopt-noscale | ✓ 2.80 ms(3/3) | ✓ 7.52 ms(3/3) | ✓ 0.059 s(3/3) | ✓ 0.088 s(3/3) |
| wingopt-noparallel-rows | ✓ 4.53 ms(3/3) | ✓ 8.41 ms(3/3) | ✓ 0.055 s(3/3) | ✓ 0.092 s(3/3) |
| wingopt-equilibration | ✓ 3.96 ms(3/3) | ✓ 7.98 ms(3/3) | ✓ 0.059 s(3/3) | ✓ 0.093 s(3/3) |
| wingopt-bound-flipping | ✓ 3.60 ms(3/3) | ✓ 8.56 ms(3/3) | ✓ 0.058 s(3/3) | ✓ 0.095 s(3/3) |
| wingopt | ✓ 3.15 ms(3/3) | ✓ 7.92 ms(3/3) | ✓ 0.060 s(3/3) | ✓ 0.096 s(3/3) |
| wingopt-largest-infeasibility | ✓ 2.94 ms(3/3) | ✓ 0.010 s(3/3) | ✓ 0.067 s(3/3) | ✓ 0.088 s(3/3) |
| clp | ✓ 3.34 ms(3/3) | ✓ 0.012 s(3/3) | ✓ 0.059 s(3/3) | ✓ 0.115 s(3/3) |
| wingopt-recompute | ✓ 4.66 ms(3/3) | ✓ 0.011 s(3/3) | ✓ 0.071 s(3/3) | ✓ 0.111 s(3/3) |
| highs | ✓ 8.60 ms(3/3) | ✓ 0.025 s(3/3) | ✓ 0.116 s(3/3) | ✓ 0.247 s(3/3) |
| cbc | ✓ 0.014 s(3/3) | ✓ 0.046 s(3/3) | ✓ 0.172 s(3/3) | ✓ 0.365 s(3/3) |
| wingopt-ipm-rows | ✓ 8.95 ms(3/3) | ✓ 0.030 s(3/3) | ✓ 0.161 s(3/3) | ✓ 0.548 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-ipm-noparallel-rows | ✓ 7.00 ms(3/3) | ✓ 0.031 s(3/3) | ✓ 0.162 s(3/3) | ✓ 0.556 s(3/3) |
| wingopt-ipm | ✓ 6.37 ms(3/3) | ✓ 0.028 s(3/3) | ✓ 0.177 s(3/3) | ✓ 0.555 s(3/3) |
| wingopt-dense-inverse | ✓ 4.72 ms(3/3) | ✓ 0.026 s(3/3) | ✓ 0.206 s(3/3) | ✓ 0.556 s(3/3) |
| wingopt-ipm-dense | ✓ 7.13 ms(3/3) | ✓ 0.028 s(3/3) | ✓ 0.171 s(3/3) | ✓ 0.608 s(3/3) |
| wingopt-ipm-path | ✓ 7.31 ms(3/3) | ✓ 0.038 s(3/3) | ✓ 0.250 s(3/3) | ✓ 0.723 s(3/3) |
| glop | ✓ 7.58 ms(3/3) | ✓ 0.036 s(3/3) | ✓ 0.253 s(3/3) | ✓ 0.741 s(3/3) |
| wingopt-ipm-ones | ✓ 0.014 s(3/3) | ✓ 0.037 s(3/3) | ✓ 0.257 s(3/3) | ✓ 0.756 s(3/3) |
| highs-ipm | ✓ 0.020 s(3/3) | ✓ 0.074 s(3/3) | ✓ 0.310 s(3/3) | ✓ 0.722 s(3/3) |
| glpk | ✓ 8.13 ms(3/3) | ✓ 0.045 s(3/3) | ✓ 0.352 s(3/3) | ✓ 1.181 s(3/3) |
| glpk-ipm | ✓ 7.52 ms(3/3) | ✓ 0.043 s(3/3) | ✓ 0.384 s(3/3) | ✓ 1.242 s(3/3) |
| scip | ✓ 0.026 s(3/3) | ✓ 0.094 s(3/3) | ✓ 0.584 s(3/3) | ✓ 1.657 s(3/3) |
| wingopt-primal-update | ✓ 8.56 ms(3/3) | ✓ 0.057 s(3/3) | ✓ 0.514 s(3/3) | ✓ 2.040 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-primal | ✓ 0.012 s(3/3) | ✓ 0.057 s(3/3) | ✓ 0.555 s(3/3) | ✓ 2.142 s(3/3) |
| wingopt-ipm-affine | ✓ 0.012 s(3/3) | ✓ 0.110 s(3/3) | ✓ 0.669 s(3/3) | ✓ 2.245 s(3/3) |
| pdlp-tight | ✓ 0.061 s(3/3) | ✓ 0.197 s(3/3) | ✓ 1.351 s(3/3) | ✓ 2.593 s(3/3) |
| wingopt-primal-devex | ✓ 0.015 s(3/3) | ✓ 0.156 s(3/3) | ✓ 0.966 s(3/3) | ✓ 3.671 s(3/3) |
| cpsat | ✓ 0.145 s(3/3) | ✓ 0.525 s(3/3) | ✓ 3.246 s(3/3) | ✓ 8.328 s(3/3) |
| wingopt-primal-dantzig | ✓ 0.044 s(3/3) | ✓ 0.534 s(3/3) | ✓ 7.057 s(3/3) | ✓ 34.0 s(3/3) |
| pdlp | △ 0.054 s(1/3) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |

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
| 実行した期間 | 2026-11-02T15:28:17+00:00 〜 2026-11-02T15:47:50+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cc139c45dc61da38b77d1ec870825d89bbe2c4a9(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `8b9072dda396d890daf53fe44427ad0b0b63f30c+dirty`・wingopt `cc139c45dc61da38b77d1ec870825d89bbe2c4a9(release)` |
