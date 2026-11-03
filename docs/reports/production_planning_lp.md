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

- 最も良い方式は glop(解けた数 8/8、時間の幾何平均 0.096 s)。
- wingopt で最も良いのは wingopt-mip(解けた数 8/8、シフト付きの時間で glop の 1.6 倍)。
- 最も大きい 200x52 で最速は glop(0.318 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:8/8 回(制約の違反 計 3459 件・目的値の食い違い 計 0 件・エラー 0 回)
- pdlp-tight:7/8 回(制約の違反 計 177 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glop | 8/8 | 0.096 s | 0.145 s | 5,046 |
| 2 | clp | 8/8 | 0.084 s | 0.146 s | 9,032 |
| 3 | highs | 8/8 | 0.108 s | 0.156 s | 8,984 |
| 4 | cbc | 8/8 | 0.132 s | 0.207 s | 9,031 |
| 5 | wingopt-mip | 8/8 | 0.123 s | 0.230 s | 9,034 |
| 6 | wingopt-noparallel-rows | 8/8 | 0.127 s | 0.232 s | 9,034 |
| 7 | wingopt | 8/8 | 0.121 s | 0.232 s | 9,034 |
| 8 | wingopt-noscale | 8/8 | 0.128 s | 0.237 s | 9,015 |
| 9 | wingopt-bound-flipping | 8/8 | 0.133 s | 0.237 s | 9,034 |
| 10 | wingopt-ipm | 8/8 | 0.320 s | 0.734 s | 23 |
| 11 | wingopt-ipm-noparallel-rows | 8/8 | 0.335 s | 0.762 s | 23 |
| 12 | wingopt-ipm-rows | 8/8 | 0.338 s | 0.770 s | 23 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | highs-ipm | 8/8 | 0.470 s | 0.870 s | 25 |
| 14 | glpk-ipm | 8/8 | 0.334 s | 0.879 s | - |
| 15 | glpk | 8/8 | 0.388 s | 0.981 s | 5,556 |
| 16 | wingopt-recompute | 8/8 | 0.467 s | 1.126 s | 9,034 |
| 17 | wingopt-largest-infeasibility | 8/8 | 0.777 s | 1.446 s | 19,135 |
| 18 | wingopt-primal | 8/8 | 1.837 s | 3.930 s | 17,729 |
| 19 | scip | 8/8 | 3.204 s | 8.471 s | 24,219 |
| 20 | wingopt-ipm-dense | 7/8 | 4.434 s | 14.1 s | 22 |
| 21 | wingopt-dense-inverse | 2/8 | 1.122 s | 34.2 s | 1,023 |
| 22 | pdlp-tight | 1/8 | 3.667 s | 47.1 s | 115,520 |
| 23 | pdlp | 0/8 | - | 60.0 s | - |
| 24 | cpsat | 0/8 | - | 60.0 s | - |

---


## 問題

季節で揺れる需要に対して、製品ごと・期間ごとに作る量と持ち越す在庫を決め、生産費・在庫費・欠品費の合計を最小にする問題です。在庫の釣り合いの等式が期間をまたいでつながる(階段状の構造)LP で、係数は小数で大きさの桁が製品ごとに違います。行の数が多いので、単体法の 1 反復の重さの差が出ます。(解説:[production_planning.md](../problems/production_planning.md))

![解の例](production_planning_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glop | Google | `inventory/ortools` | glop | 既定 | ✓最適 8 |
| clp | COIN-OR | `inventory/ortools` | clp | 既定 | ✓最適 8 |
| highs | HiGHS | `inventory/highspy` | highs | 既定 | ✓最適 8 |
| cbc | COIN-OR | `inventory/pulp` | cbc | 既定 | ✓最適 8 |
| wingopt-mip | wingopt | `inventory/wingopt` | wingopt.mip | 既定 | ✓最適 8 |
| wingopt-noparallel-rows | wingopt | `inventory/wingopt` | wingopt.lp | lp.presolve.parallel_rows=False | ✓最適 8 |
| wingopt | wingopt | `inventory/wingopt` | wingopt.lp | 既定 | ✓最適 8 |
| wingopt-noscale | wingopt | `inventory/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 8 |
| wingopt-bound-flipping | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 8 |
| wingopt-ipm | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 8 |
| wingopt-ipm-noparallel-rows | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.presolve.parallel_rows=False | ✓最適 8 |
| wingopt-ipm-rows | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 8 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs-ipm | HiGHS | `inventory/highspy` | highs | solver=ipm | ✓最適 8 |
| glpk-ipm | GLPK | `inventory/glpk` | glpk | method=interior | ✓最適 8 |
| glpk | GLPK | `inventory/glpk` | glpk | 既定 | ✓最適 8 |
| wingopt-recompute | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 8 |
| wingopt-largest-infeasibility | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 8 |
| wingopt-primal | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 8 |
| scip | SCIP | `inventory/pyscipopt` | scip | 既定 | ✓最適 8 |
| wingopt-ipm-dense | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 7 ✗解なし(時間切れ) 1 |
| wingopt-dense-inverse | wingopt | `inventory/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✗解なし(時間切れ) 6 ✓最適 2 |
| pdlp-tight | Google | `inventory/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✗検証で違反 7 ✓最適 1 |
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

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x24 | 50x52 | 100x52 | 200x52 |
| --- | ---: | ---: | ---: | ---: |
| glop | ✓ 0.023 s(2/2) | ✓ 0.122 s(2/2) | ✓ 0.102 s(2/2) | ✓ 0.297 s(2/2) |
| clp | ✓ 0.011 s(2/2) | ✓ 0.083 s(2/2) | ✓ 0.152 s(2/2) | ✓ 0.341 s(2/2) |
| highs | ✓ 0.027 s(2/2) | ✓ 0.093 s(2/2) | ✓ 0.160 s(2/2) | ✓ 0.343 s(2/2) |
| cbc | ✓ 0.024 s(2/2) | ✓ 0.120 s(2/2) | ✓ 0.227 s(2/2) | ✓ 0.461 s(2/2) |
| wingopt-mip | ✓ 0.015 s(2/2) | ✓ 0.128 s(2/2) | ✓ 0.217 s(2/2) | ✓ 0.569 s(2/2) |
| wingopt-noparallel-rows | ✓ 0.017 s(2/2) | ✓ 0.124 s(2/2) | ✓ 0.211 s(2/2) | ✓ 0.577 s(2/2) |
| wingopt | ✓ 0.014 s(2/2) | ✓ 0.122 s(2/2) | ✓ 0.224 s(2/2) | ✓ 0.575 s(2/2) |
| wingopt-noscale | ✓ 0.017 s(2/2) | ✓ 0.107 s(2/2) | ✓ 0.256 s(2/2) | ✓ 0.570 s(2/2) |
| wingopt-bound-flipping | ✓ 0.019 s(2/2) | ✓ 0.119 s(2/2) | ✓ 0.238 s(2/2) | ✓ 0.575 s(2/2) |
| wingopt-ipm | ✓ 0.020 s(2/2) | ✓ 0.327 s(2/2) | ✓ 0.971 s(2/2) | ✓ 1.675 s(2/2) |
| wingopt-ipm-noparallel-rows | ✓ 0.020 s(2/2) | ✓ 0.366 s(2/2) | ✓ 1.052 s(2/2) | ✓ 1.650 s(2/2) |
| wingopt-ipm-rows | ✓ 0.023 s(2/2) | ✓ 0.305 s(2/2) | ✓ 1.137 s(2/2) | ✓ 1.653 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x24 | 50x52 | 100x52 | 200x52 |
| --- | ---: | ---: | ---: | ---: |
| highs-ipm | ✓ 0.052 s(2/2) | ✓ 0.576 s(2/2) | ✓ 0.734 s(2/2) | ✓ 2.211 s(2/2) |
| glpk-ipm | ✓ 0.017 s(2/2) | ✓ 0.298 s(2/2) | ✓ 1.098 s(2/2) | ✓ 2.208 s(2/2) |
| glpk | ✓ 0.024 s(2/2) | ✓ 0.313 s(2/2) | ✓ 1.244 s(2/2) | ✓ 2.483 s(2/2) |
| wingopt-recompute | ✓ 0.033 s(2/2) | ✓ 0.432 s(2/2) | ✓ 1.030 s(2/2) | ✓ 3.270 s(2/2) |
| wingopt-largest-infeasibility | ✓ 0.092 s(2/2) | ✓ 1.730 s(2/2) | ✓ 1.937 s(2/2) | ✓ 1.181 s(2/2) |
| wingopt-primal | ✓ 0.113 s(2/2) | ✓ 2.039 s(2/2) | ✓ 4.332 s(2/2) | ✓ 11.4 s(2/2) |
| scip | ✓ 0.156 s(2/2) | ✓ 1.856 s(2/2) | ✓ 9.231 s(2/2) | ✓ 39.5 s(2/2) |
| wingopt-ipm-dense | ✓ 0.196 s(2/2) | ✓ 6.385 s(2/2) | ✓ 19.4 s(2/2) | △ 57.1 s(1/2) |
| wingopt-dense-inverse | ✓ 1.122 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| pdlp-tight | △ 3.667 s(1/2) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |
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
| 実行した期間 | 2026-11-03T02:05:55+00:00 〜 2026-11-03T02:31:56+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `d3957652b941c8a0c830c5d8867640b9413d3e94+dirty`・wingopt `cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)` |
