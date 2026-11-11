---
marp: true
paginate: true
title: "production_planning_lp"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# production_planning_lp

多期間の生産計画(行の多い階段状の LP)で、全ソルバーの速さを大きさごとに比べる

## 結論

- 最も良い方式は clp(解けた数 8/8、時間の幾何平均 0.085 s)。
- wingopt で最も良いのは wingopt-mip(解けた数 8/8、シフト付きの時間で clp の 1.5 倍)。
- 最も大きい 200x52 で最速は highs(0.352 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:8/8 回(制約の違反 計 3459 件・目的値の食い違い 計 0 件・エラー 0 回)
- pdlp-tight:7/8 回(制約の違反 計 177 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | clp | 8/8 | 0.085 s | 0.152 s | 9,032 |
| 2 | glop | 8/8 | 0.091 s | 0.160 s | 5,046 |
| 3 | highs | 8/8 | 0.101 s | 0.162 s | 8,984 |
| 4 | cbc | 8/8 | 0.143 s | 0.226 s | 9,031 |
| 5 | wingopt-mip | 8/8 | 0.124 s | 0.226 s | 9,034 |
| 6 | wingopt-noscale | 8/8 | 0.118 s | 0.231 s | 9,015 |
| 7 | wingopt-noparallel-rows | 8/8 | 0.122 s | 0.236 s | 9,034 |
| 8 | wingopt-noperturbation | 8/8 | 0.121 s | 0.236 s | 9,034 |
| 9 | wingopt-bound-flipping | 8/8 | 0.121 s | 0.238 s | 9,034 |
| 10 | wingopt | 8/8 | 0.130 s | 0.244 s | 9,034 |
| 11 | wingopt-harris | 8/8 | 0.132 s | 0.247 s | 9,034 |
| 12 | wingopt-ipm-noparallel-rows | 8/8 | 0.312 s | 0.719 s | 23 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm | 8/8 | 0.309 s | 0.745 s | 23 |
| 14 | wingopt-ipm-rows | 8/8 | 0.322 s | 0.764 s | 23 |
| 15 | highs-ipm | 8/8 | 0.389 s | 0.878 s | 25 |
| 16 | glpk-ipm | 8/8 | 0.340 s | 0.980 s | - |
| 17 | glpk | 8/8 | 0.366 s | 1.002 s | 5,556 |
| 18 | wingopt-recompute | 8/8 | 0.447 s | 1.209 s | 9,034 |
| 19 | wingopt-largest-infeasibility | 8/8 | 0.742 s | 1.412 s | 19,135 |
| 20 | wingopt-primal | 8/8 | 1.874 s | 4.003 s | 17,729 |
| 21 | scip | 8/8 | 3.078 s | 8.592 s | 24,219 |
| 22 | wingopt-ipm-dense | 6/8 | 2.646 s | 13.6 s | 22 |
| 23 | wingopt-dense-inverse | 2/8 | 0.947 s | 34.0 s | 1,023 |
| 24 | pdlp-tight | 1/8 | 3.559 s | 47.0 s | 115,520 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-cp | 0/8 | - | 60.0 s | - |
| 26 | wingopt-ls | 0/8 | - | 60.0 s | - |
| 27 | pdlp | 0/8 | - | 60.0 s | - |
| 28 | cpsat | 0/8 | - | 60.0 s | - |

---


## 問題

季節で揺れる需要に対して、製品ごと・期間ごとに作る量と持ち越す在庫を決め、生産費・在庫費・欠品費の合計を最小にする問題です。在庫の釣り合いの等式が期間をまたいでつながる(階段状の構造)LP で、係数は小数で大きさの桁が製品ごとに違います。行の数が多いので、単体法の 1 反復の重さの差が出ます。(解説:[production_planning.md](../problems/production_planning.md))

![解の例](production_planning_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| clp | COIN-OR | `inventory/ortools` | clp | 既定 | ✓最適 8 |
| glop | Google | `inventory/ortools` | glop | 既定 | ✓最適 8 |
| highs | HiGHS | `inventory/highspy` | highs | 既定 | ✓最適 8 |
| cbc | COIN-OR | `inventory/pulp` | cbc | 既定 | ✓最適 8 |
| wingopt-mip | wingopt | `inventory/wingopt` | wingopt.mip | 既定 | ✓最適 8 |
| wingopt-noscale | wingopt | `inventory/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 8 |
| wingopt-noparallel-rows | wingopt | `inventory/wingopt` | wingopt.lp | lp.presolve.parallel_rows=False | ✓最適 8 |
| wingopt-noperturbation | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.dual_perturbation=False | ✓最適 8 |
| wingopt-bound-flipping | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 8 |
| wingopt | wingopt | `inventory/wingopt` | wingopt.lp | 既定 | ✓最適 8 |
| wingopt-harris | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.dual_ratio=harris | ✓最適 8 |
| wingopt-ipm-noparallel-rows | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.presolve.parallel_rows=False | ✓最適 8 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-ipm | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 8 |
| wingopt-ipm-rows | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 8 |
| highs-ipm | HiGHS | `inventory/highspy` | highs | solver=ipm | ✓最適 8 |
| glpk-ipm | GLPK | `inventory/glpk` | glpk | method=interior | ✓最適 8 |
| glpk | GLPK | `inventory/glpk` | glpk | 既定 | ✓最適 8 |
| wingopt-recompute | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 8 |
| wingopt-largest-infeasibility | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 8 |
| wingopt-primal | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 8 |
| scip | SCIP | `inventory/pyscipopt` | scip | 既定 | ✓最適 8 |
| wingopt-ipm-dense | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt-dense-inverse | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✗解なし(時間切れ) 6 ✓最適 2 |
| pdlp-tight | Google | `inventory/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✗検証で違反 7 ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp | wingopt | `inventory/wingopt` | wingopt.cp | 既定 | —非対応 8 |
| wingopt-ls | wingopt | `inventory/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 8 |
| pdlp | Google | `inventory/ortools` | pdlp | 既定 | ✗検証で違反 8 |
| cpsat | Google | `inventory/cpsat` | cpsat | 既定 | —非対応 8 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](production_planning_lp/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](production_planning_lp/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](production_planning_lp/scaling.svg)

---

## 詳細:反復回数

![反復回数](production_planning_lp/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x24 | 50x52 | 100x52 | 200x52 |
| --- | ---: | ---: | ---: | ---: |
| clp | ✓ 0.012 s(2/2) | ✓ 0.079 s(2/2) | ✓ 0.150 s(2/2) | ✓ 0.371 s(2/2) |
| glop | ✓ 0.014 s(2/2) | ✓ 0.120 s(2/2) | ✓ 0.124 s(2/2) | ✓ 0.338 s(2/2) |
| highs | ✓ 0.017 s(2/2) | ✓ 0.099 s(2/2) | ✓ 0.178 s(2/2) | ✓ 0.352 s(2/2) |
| cbc | ✓ 0.025 s(2/2) | ✓ 0.137 s(2/2) | ✓ 0.239 s(2/2) | ✓ 0.508 s(2/2) |
| wingopt-mip | ✓ 0.018 s(2/2) | ✓ 0.111 s(2/2) | ✓ 0.201 s(2/2) | ✓ 0.581 s(2/2) |
| wingopt-noscale | ✓ 0.016 s(2/2) | ✓ 0.101 s(2/2) | ✓ 0.195 s(2/2) | ✓ 0.620 s(2/2) |
| wingopt-noparallel-rows | ✓ 0.016 s(2/2) | ✓ 0.111 s(2/2) | ✓ 0.199 s(2/2) | ✓ 0.626 s(2/2) |
| wingopt-noperturbation | ✓ 0.015 s(2/2) | ✓ 0.111 s(2/2) | ✓ 0.204 s(2/2) | ✓ 0.624 s(2/2) |
| wingopt-bound-flipping | ✓ 0.014 s(2/2) | ✓ 0.115 s(2/2) | ✓ 0.209 s(2/2) | ✓ 0.623 s(2/2) |
| wingopt | ✓ 0.016 s(2/2) | ✓ 0.120 s(2/2) | ✓ 0.240 s(2/2) | ✓ 0.605 s(2/2) |
| wingopt-harris | ✓ 0.016 s(2/2) | ✓ 0.155 s(2/2) | ✓ 0.204 s(2/2) | ✓ 0.619 s(2/2) |
| wingopt-ipm-noparallel-rows | ✓ 0.021 s(2/2) | ✓ 0.302 s(2/2) | ✓ 0.840 s(2/2) | ✓ 1.780 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x24 | 50x52 | 100x52 | 200x52 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-ipm | ✓ 0.019 s(2/2) | ✓ 0.296 s(2/2) | ✓ 0.854 s(2/2) | ✓ 1.878 s(2/2) |
| wingopt-ipm-rows | ✓ 0.020 s(2/2) | ✓ 0.299 s(2/2) | ✓ 1.007 s(2/2) | ✓ 1.803 s(2/2) |
| highs-ipm | ✓ 0.042 s(2/2) | ✓ 0.297 s(2/2) | ✓ 0.698 s(2/2) | ✓ 2.650 s(2/2) |
| glpk-ipm | ✓ 0.015 s(2/2) | ✓ 0.292 s(2/2) | ✓ 1.217 s(2/2) | ✓ 2.570 s(2/2) |
| glpk | ✓ 0.019 s(2/2) | ✓ 0.288 s(2/2) | ✓ 1.207 s(2/2) | ✓ 2.667 s(2/2) |
| wingopt-recompute | ✓ 0.026 s(2/2) | ✓ 0.419 s(2/2) | ✓ 0.962 s(2/2) | ✓ 3.783 s(2/2) |
| wingopt-largest-infeasibility | ✓ 0.079 s(2/2) | ✓ 1.489 s(2/2) | ✓ 1.854 s(2/2) | ✓ 1.380 s(2/2) |
| wingopt-primal | ✓ 0.133 s(2/2) | ✓ 1.849 s(2/2) | ✓ 3.893 s(2/2) | ✓ 12.9 s(2/2) |
| scip | ✓ 0.139 s(2/2) | ✓ 1.730 s(2/2) | ✓ 8.531 s(2/2) | ✓ 43.7 s(2/2) |
| wingopt-ipm-dense | ✓ 0.183 s(2/2) | ✓ 5.626 s(2/2) | ✓ 18.0 s(2/2) | ✗解なし(時間切れ) |
| wingopt-dense-inverse | ✓ 0.947 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| pdlp-tight | △ 3.559 s(1/2) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x24 | 50x52 | 100x52 | 200x52 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-cp | —非対応 | —非対応 | —非対応 | —非対応 |
| wingopt-ls | —非対応 | —非対応 | —非対応 | —非対応 |
| pdlp | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |
| cpsat | —非対応 | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:正しさの食い違い
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- pdlp | 20x24 | seed 0:制約の違反 175 件、目的値の食い違い 0 件
- pdlp | 20x24 | seed 1:制約の違反 129 件、目的値の食い違い 0 件
- pdlp-tight | 20x24 | seed 1:制約の違反 6 件、目的値の食い違い 0 件
- pdlp | 50x52 | seed 0:制約の違反 351 件、目的値の食い違い 0 件
- pdlp-tight | 50x52 | seed 0:制約の違反 21 件、目的値の食い違い 0 件
- pdlp | 50x52 | seed 1:制約の違反 676 件、目的値の食い違い 0 件
- pdlp-tight | 50x52 | seed 1:制約の違反 23 件、目的値の食い違い 0 件
- pdlp | 100x52 | seed 0:制約の違反 521 件、目的値の食い違い 0 件
- pdlp-tight | 100x52 | seed 0:制約の違反 22 件、目的値の食い違い 0 件
- pdlp | 100x52 | seed 1:制約の違反 559 件、目的値の食い違い 0 件
- pdlp-tight | 100x52 | seed 1:制約の違反 34 件、目的値の食い違い 0 件
- pdlp | 200x52 | seed 0:制約の違反 61 件、目的値の食い違い 0 件
- pdlp-tight | 200x52 | seed 0:制約の違反 16 件、目的値の食い違い 0 件
- pdlp | 200x52 | seed 1:制約の違反 987 件、目的値の食い違い 0 件
- pdlp-tight | 200x52 | seed 1:制約の違反 55 件、目的値の食い違い 0 件

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | production_planning |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 20x24・50x52・100x52・200x52 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T06:16:48+00:00 〜 2026-11-11T06:47:33+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
