---
marp: true
paginate: true
title: "transportation_lp_large"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# transportation_lp_large

大規模な輸送問題(最大 225 万変数の LP)で、全ソルバーの伸び方を比べる

## 結論

- 最も良い方式は clp(解けた数 3/3、時間の幾何平均 2.161 s)。
- wingopt で最も良いのは wingopt-largest-infeasibility(解けた数 3/3、シフト付きの時間で clp の 1.1 倍)。
- 最も大きい 1500x1500 で最速は clp(7.388 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:3/3 回(制約の違反 計 240 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | clp | 3/3 | 2.161 s | 3.242 s | 3,189 |
| 2 | wingopt-largest-infeasibility | 3/3 | 2.138 s | 3.714 s | 2,749 |
| 3 | wingopt-noparallel-rows | 3/3 | 2.369 s | 3.997 s | 2,674 |
| 4 | wingopt | 3/3 | 2.413 s | 4.068 s | 2,674 |
| 5 | wingopt-harris | 3/3 | 2.371 s | 4.096 s | 2,674 |
| 6 | wingopt-bound-flipping | 3/3 | 2.379 s | 4.128 s | 2,674 |
| 7 | wingopt-noperturbation | 3/3 | 2.376 s | 4.208 s | 2,685 |
| 8 | wingopt-mip | 3/3 | 2.523 s | 4.249 s | 2,674 |
| 9 | highs | 3/3 | 3.653 s | 5.231 s | 3,004 |
| 10 | cbc | 3/3 | 4.322 s | 5.790 s | 2,892 |
| 11 | wingopt-recompute | 3/3 | 3.567 s | 5.804 s | 2,674 |
| 12 | highs-ipm | 3/3 | 13.6 s | 17.8 s | 31 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm | 3/3 | 15.0 s | 20.4 s | 28 |
| 14 | wingopt-ipm-noparallel-rows | 3/3 | 14.9 s | 20.5 s | 28 |
| 15 | wingopt-ipm-rows | 3/3 | 15.3 s | 21.0 s | 28 |
| 16 | wingopt-dense-inverse | 3/3 | 17.7 s | 24.3 s | 2,674 |
| 17 | wingopt-ipm-dense | 3/3 | 20.1 s | 27.7 s | 28 |
| 18 | glop | 3/3 | 26.9 s | 35.7 s | 8,223 |
| 19 | scip | 3/3 | 34.5 s | 39.3 s | 4,301 |
| 20 | pdlp-tight | 3/3 | 52.7 s | 57.4 s | 2,325 |
| 21 | glpk-ipm | 2/3 | 24.0 s | 67.8 s | - |
| 22 | glpk | 2/3 | 25.9 s | 69.6 s | 6,390 |
| 23 | wingopt-primal | 1/3 | 33.1 s | 150.6 s | 50,486 |
| 24 | cpsat | 1/3 | 41.4 s | 160.3 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-cp | 0/3 | - | 300.0 s | - |
| 26 | wingopt-ls | 0/3 | - | 300.0 s | - |
| 27 | pdlp | 0/3 | - | 300.0 s | - |

---


## 問題

複数の工場から複数の店へ、需要を満たしながら輸送費が最も安くなるように運ぶ量を決める問題です。変数がすべて連続の LP(線形計画問題)で、LP ソルバーの速さを比べるのに使います。(解説:[transportation.md](../problems/transportation.md))

![解の例](transportation_lp_large/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| clp | COIN-OR | `route/ortools` | clp | 既定 | ✓最適 3 |
| wingopt-largest-infeasibility | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 3 |
| wingopt-noparallel-rows | wingopt | `route/wingopt` | wingopt.lp | lp.presolve.parallel_rows=False | ✓最適 3 |
| wingopt | wingopt | `route/wingopt` | wingopt.lp | 既定 | ✓最適 3 |
| wingopt-harris | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_ratio=harris | ✓最適 3 |
| wingopt-bound-flipping | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 3 |
| wingopt-noperturbation | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_perturbation=False | ✓最適 3 |
| wingopt-mip | wingopt | `route/wingopt` | wingopt.mip | 既定 | ✓最適 3 |
| highs | HiGHS | `route/highspy` | highs | 既定 | ✓最適 3 |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 3 |
| wingopt-recompute | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 3 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 3 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 3 |
| wingopt-ipm-noparallel-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.presolve.parallel_rows=False | ✓最適 3 |
| wingopt-ipm-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 3 |
| wingopt-dense-inverse | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✓最適 3 |
| wingopt-ipm-dense | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 3 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 3 |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 3 |
| pdlp-tight | Google | `route/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 3 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 2 ✗時間超過 1 |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 2 ✗解なし(時間切れ) 1 |
| wingopt-primal | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✗解なし(時間切れ) 2 ✓最適 1 |
| cpsat | Google | `route/cpsat` | cpsat | 既定 | ✗解なし(時間切れ) 2 ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp | wingopt | `route/wingopt` | wingopt.cp | 既定 | —非対応 3 |
| wingopt-ls | wingopt | `route/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 3 |
| pdlp | Google | `route/ortools` | pdlp | 既定 | ✗検証で違反 3 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](transportation_lp_large/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](transportation_lp_large/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](transportation_lp_large/scaling.svg)

---

## 詳細:反復回数

![反復回数](transportation_lp_large/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 500x500 | 1000x1000 | 1500x1500 |
| --- | ---: | ---: | ---: |
| clp | ✓ 0.503 s(1/1) | ✓ 2.715 s(1/1) | ✓ 7.388 s(1/1) |
| wingopt-largest-infeasibility | ✓ 0.404 s(1/1) | ✓ 2.431 s(1/1) | ✓ 9.941 s(1/1) |
| wingopt-noparallel-rows | ✓ 0.432 s(1/1) | ✓ 3.027 s(1/1) | ✓ 10.2 s(1/1) |
| wingopt | ✓ 0.446 s(1/1) | ✓ 2.998 s(1/1) | ✓ 10.5 s(1/1) |
| wingopt-harris | ✓ 0.418 s(1/1) | ✓ 2.967 s(1/1) | ✓ 10.7 s(1/1) |
| wingopt-bound-flipping | ✓ 0.415 s(1/1) | ✓ 2.990 s(1/1) | ✓ 10.8 s(1/1) |
| wingopt-noperturbation | ✓ 0.400 s(1/1) | ✓ 2.987 s(1/1) | ✓ 11.2 s(1/1) |
| wingopt-mip | ✓ 0.448 s(1/1) | ✓ 3.321 s(1/1) | ✓ 10.8 s(1/1) |
| highs | ✓ 0.875 s(1/1) | ✓ 4.480 s(1/1) | ✓ 12.4 s(1/1) |
| cbc | ✓ 1.182 s(1/1) | ✓ 5.170 s(1/1) | ✓ 13.2 s(1/1) |
| wingopt-recompute | ✓ 0.632 s(1/1) | ✓ 4.723 s(1/1) | ✓ 15.2 s(1/1) |
| highs-ipm | ✓ 2.851 s(1/1) | ✓ 17.1 s(1/1) | ✓ 51.3 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 500x500 | 1000x1000 | 1500x1500 |
| --- | ---: | ---: | ---: |
| wingopt-ipm | ✓ 2.567 s(1/1) | ✓ 21.1 s(1/1) | ✓ 61.6 s(1/1) |
| wingopt-ipm-noparallel-rows | ✓ 2.559 s(1/1) | ✓ 19.5 s(1/1) | ✓ 66.4 s(1/1) |
| wingopt-ipm-rows | ✓ 2.573 s(1/1) | ✓ 20.3 s(1/1) | ✓ 68.0 s(1/1) |
| wingopt-dense-inverse | ✓ 2.807 s(1/1) | ✓ 23.9 s(1/1) | ✓ 82.8 s(1/1) |
| wingopt-ipm-dense | ✓ 2.975 s(1/1) | ✓ 25.9 s(1/1) | ✓ 104.8 s(1/1) |
| glop | ✓ 3.851 s(1/1) | ✓ 37.9 s(1/1) | ✓ 133.4 s(1/1) |
| scip | ✓ 8.094 s(1/1) | ✓ 59.9 s(1/1) | ✓ 85.0 s(1/1) |
| pdlp-tight | ✓ 14.6 s(1/1) | ✓ 57.2 s(1/1) | ✓ 175.4 s(1/1) |
| glpk-ipm | ✓ 7.481 s(1/1) | ✓ 77.0 s(1/1) | ✗時間超過 |
| glpk | ✓ 8.731 s(1/1) | ✓ 77.0 s(1/1) | ✗解なし(時間切れ) |
| wingopt-primal | ✓ 33.1 s(1/1) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| cpsat | ✓ 41.4 s(1/1) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 500x500 | 1000x1000 | 1500x1500 |
| --- | ---: | ---: | ---: |
| wingopt-cp | —非対応 | —非対応 | —非対応 |
| wingopt-ls | —非対応 | —非対応 | —非対応 |
| pdlp | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |

---

<!-- _class: dense -->

## 詳細:正しさの食い違い
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- pdlp | 500x500 | seed 0:制約の違反 126 件、目的値の食い違い 0 件
- pdlp | 1000x1000 | seed 0:制約の違反 81 件、目的値の食い違い 0 件
- pdlp | 1500x1500 | seed 0:制約の違反 33 件、目的値の食い違い 0 件

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | transportation |
| 時間制限 | 300.0 秒(total) |
| スレッド数 | 1 |
| seed | 0(繰り返し 1 回) |
| インスタンス | 500x500・1000x1000・1500x1500 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T07:27:42+00:00 〜 2026-11-11T08:45:55+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
