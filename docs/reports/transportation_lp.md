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

- 最も良い方式は wingopt-largest-infeasibility(解けた数 12/12、時間の幾何平均 0.017 s)。
- wingopt の wingopt-largest-infeasibility が最も良い方式。
- 最も大きい 300x300 で最速は wingopt-largest-infeasibility(0.095 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:11/12 回(制約の違反 計 267 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-largest-infeasibility | 12/12 | 0.017 s | 0.039 s | 413 |
| 2 | wingopt-nopresolve | 12/12 | 0.016 s | 0.040 s | 417 |
| 3 | wingopt-noscale | 12/12 | 0.017 s | 0.041 s | 417 |
| 4 | wingopt-equilibration | 12/12 | 0.019 s | 0.044 s | 417 |
| 5 | wingopt | 12/12 | 0.019 s | 0.045 s | 417 |
| 6 | wingopt-bound-flipping | 12/12 | 0.019 s | 0.045 s | 417 |
| 7 | clp | 12/12 | 0.023 s | 0.049 s | 477 |
| 8 | wingopt-recompute | 12/12 | 0.022 s | 0.056 s | 417 |
| 9 | highs | 12/12 | 0.052 s | 0.104 s | 480 |
| 10 | wingopt-dense-inverse | 12/12 | 0.039 s | 0.121 s | 417 |
| 11 | cbc | 12/12 | 0.083 s | 0.162 s | 456 |
| 12 | wingopt-ipm | 12/12 | 0.062 s | 0.183 s | 17 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm-rows | 12/12 | 0.061 s | 0.184 s | 17 |
| 14 | wingopt-ipm-dense | 12/12 | 0.059 s | 0.206 s | 17 |
| 15 | wingopt-ipm-path | 12/12 | 0.077 s | 0.237 s | 30 |
| 16 | wingopt-ipm-ones | 12/12 | 0.083 s | 0.258 s | 28 |
| 17 | highs-ipm | 12/12 | 0.135 s | 0.288 s | 19 |
| 18 | glop | 12/12 | 0.088 s | 0.291 s | 1,063 |
| 19 | glpk | 12/12 | 0.113 s | 0.435 s | 1,071 |
| 20 | glpk-ipm | 12/12 | 0.112 s | 0.450 s | - |
| 21 | scip | 12/12 | 0.219 s | 0.590 s | 624 |
| 22 | wingopt-primal | 12/12 | 0.124 s | 0.591 s | 7,776 |
| 23 | wingopt-primal-update | 12/12 | 0.133 s | 0.703 s | 7,776 |
| 24 | wingopt-ipm-affine | 12/12 | 0.182 s | 0.704 s | 84 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | pdlp-tight | 12/12 | 0.457 s | 1.081 s | 1,605 |
| 26 | cpsat | 12/12 | 1.169 s | 2.796 s | - |
| 27 | wingopt-primal-dantzig | 12/12 | 1.448 s | 6.741 s | 16,448 |
| 28 | wingopt-primal-devex | 12/12 | 1.964 s | 8.904 s | 16,448 |
| 29 | pdlp | 1/12 | 0.044 s | 49.5 s | 960 |

---


## 問題

複数の工場から複数の店へ、需要を満たしながら輸送費が最も安くなるように運ぶ量を決める問題です。変数がすべて連続の LP(線形計画問題)で、LP ソルバーの速さを比べるのに使います。(解説:[transportation.md](../problems/transportation.md))

![解の例](transportation_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-largest-infeasibility | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 12 |
| wingopt-nopresolve | wingopt | `route/wingopt` | wingopt.lp | lp.presolve=False | ✓最適 12 |
| wingopt-noscale | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 12 |
| wingopt-equilibration | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=equilibration | ✓最適 12 |
| wingopt | wingopt | `route/wingopt` | wingopt.lp | 既定 | ✓最適 12 |
| wingopt-bound-flipping | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 12 |
| clp | COIN-OR | `route/ortools` | clp | 既定 | ✓最適 12 |
| wingopt-recompute | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 12 |
| highs | HiGHS | `route/highspy` | highs | 既定 | ✓最適 12 |
| wingopt-dense-inverse | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✓最適 12 |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 12 |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 12 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-ipm-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 12 |
| wingopt-ipm-dense | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 12 |
| wingopt-ipm-path | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=path_following | ✓最適 12 |
| wingopt-ipm-ones | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.starting_point=ones | ✓最適 12 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 12 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 12 |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 12 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 12 |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 12 |
| wingopt-primal | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 12 |
| wingopt-primal-update | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.reduced_costs=update | ✓最適 12 |
| wingopt-ipm-affine | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=affine_scaling | ✓最適 8 ✓最適(誤差を申告) 4 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| pdlp-tight | Google | `route/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 12 |
| cpsat | Google | `route/cpsat` | cpsat | 既定 | ✓最適 12 |
| wingopt-primal-dantzig | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=dantzig | ✓最適 12 |
| wingopt-primal-devex | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=devex | ✓最適 12 |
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
| wingopt-largest-infeasibility | ✓ 2.29 ms(3/3) | ✓ 6.97 ms(3/3) | ✓ 0.050 s(3/3) | ✓ 0.094 s(3/3) |
| wingopt-nopresolve | ✓ 2.14 ms(3/3) | ✓ 5.90 ms(3/3) | ✓ 0.051 s(3/3) | ✓ 0.099 s(3/3) |
| wingopt-noscale | ✓ 2.35 ms(3/3) | ✓ 7.15 ms(3/3) | ✓ 0.051 s(3/3) | ✓ 0.102 s(3/3) |
| wingopt-equilibration | ✓ 3.09 ms(3/3) | ✓ 7.08 ms(3/3) | ✓ 0.055 s(3/3) | ✓ 0.110 s(3/3) |
| wingopt | ✓ 2.64 ms(3/3) | ✓ 7.57 ms(3/3) | ✓ 0.064 s(3/3) | ✓ 0.103 s(3/3) |
| wingopt-bound-flipping | ✓ 2.46 ms(3/3) | ✓ 8.14 ms(3/3) | ✓ 0.055 s(3/3) | ✓ 0.114 s(3/3) |
| clp | ✓ 3.62 ms(3/3) | ✓ 0.011 s(3/3) | ✓ 0.063 s(3/3) | ✓ 0.120 s(3/3) |
| wingopt-recompute | ✓ 2.75 ms(3/3) | ✓ 8.91 ms(3/3) | ✓ 0.072 s(3/3) | ✓ 0.136 s(3/3) |
| highs | ✓ 8.83 ms(3/3) | ✓ 0.025 s(3/3) | ✓ 0.123 s(3/3) | ✓ 0.260 s(3/3) |
| wingopt-dense-inverse | ✓ 3.46 ms(3/3) | ✓ 0.016 s(3/3) | ✓ 0.131 s(3/3) | ✓ 0.334 s(3/3) |
| cbc | ✓ 0.013 s(3/3) | ✓ 0.046 s(3/3) | ✓ 0.214 s(3/3) | ✓ 0.368 s(3/3) |
| wingopt-ipm | ✓ 5.60 ms(3/3) | ✓ 0.028 s(3/3) | ✓ 0.176 s(3/3) | ✓ 0.530 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-ipm-rows | ✓ 5.49 ms(3/3) | ✓ 0.028 s(3/3) | ✓ 0.166 s(3/3) | ✓ 0.546 s(3/3) |
| wingopt-ipm-dense | ✓ 4.41 ms(3/3) | ✓ 0.023 s(3/3) | ✓ 0.186 s(3/3) | ✓ 0.618 s(3/3) |
| wingopt-ipm-path | ✓ 6.57 ms(3/3) | ✓ 0.033 s(3/3) | ✓ 0.235 s(3/3) | ✓ 0.688 s(3/3) |
| wingopt-ipm-ones | ✓ 6.58 ms(3/3) | ✓ 0.037 s(3/3) | ✓ 0.257 s(3/3) | ✓ 0.744 s(3/3) |
| highs-ipm | ✓ 0.019 s(3/3) | ✓ 0.074 s(3/3) | ✓ 0.318 s(3/3) | ✓ 0.759 s(3/3) |
| glop | ✓ 7.61 ms(3/3) | ✓ 0.035 s(3/3) | ✓ 0.252 s(3/3) | ✓ 0.884 s(3/3) |
| glpk | ✓ 7.28 ms(3/3) | ✓ 0.044 s(3/3) | ✓ 0.366 s(3/3) | ✓ 1.380 s(3/3) |
| glpk-ipm | ✓ 6.89 ms(3/3) | ✓ 0.042 s(3/3) | ✓ 0.385 s(3/3) | ✓ 1.414 s(3/3) |
| scip | ✓ 0.023 s(3/3) | ✓ 0.096 s(3/3) | ✓ 0.624 s(3/3) | ✓ 1.700 s(3/3) |
| wingopt-primal | ✓ 5.73 ms(3/3) | ✓ 0.044 s(3/3) | ✓ 0.474 s(3/3) | ✓ 1.951 s(3/3) |
| wingopt-primal-update | ✓ 5.67 ms(3/3) | ✓ 0.044 s(3/3) | ✓ 0.525 s(3/3) | ✓ 2.382 s(3/3) |
| wingopt-ipm-affine | ✓ 0.011 s(3/3) | ✓ 0.071 s(3/3) | ✓ 0.644 s(3/3) | ✓ 2.139 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| pdlp-tight | ✓ 0.056 s(3/3) | ✓ 0.196 s(3/3) | ✓ 1.445 s(3/3) | ✓ 2.771 s(3/3) |
| cpsat | ✓ 0.110 s(3/3) | ✓ 0.613 s(3/3) | ✓ 3.189 s(3/3) | ✓ 8.666 s(3/3) |
| wingopt-primal-dantzig | ✓ 0.039 s(3/3) | ✓ 0.480 s(3/3) | ✓ 6.697 s(3/3) | ✓ 34.7 s(3/3) |
| wingopt-primal-devex | ✓ 0.049 s(3/3) | ✓ 0.637 s(3/3) | ✓ 8.953 s(3/3) | ✓ 53.0 s(3/3) |
| pdlp | △ 0.044 s(1/3) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |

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
| 実行した期間 | 2026-11-02T10:23:29+00:00 〜 2026-11-02T10:43:41+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 1674ef52e7e1273639fb60a53464be55312db940(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `437f7a25e70909c13bffacca0154814d553ed09d+dirty`・wingopt `1674ef52e7e1273639fb60a53464be55312db940(release)` |
