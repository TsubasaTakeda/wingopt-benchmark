---
marp: true
paginate: true
title: "blending_lp"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# blending_lp

配合問題(密な LP)で、全ソルバーの速さを大きさごとに比べる

## 結論

- 最も良い方式は wingopt-noscale(解けた数 8/8、時間の幾何平均 0.218 s)。
- wingopt の wingopt-noscale が最も良い方式。
- 最も大きい 3000x600 で最速は clp(2.540 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- cbc:4/8 回(制約の違反 計 33 件・目的値の食い違い 計 0 件・エラー 0 回)
- clp:1/8 回(制約の違反 計 3 件・目的値の食い違い 計 0 件・エラー 0 回)
- glpk-ipm:2/8 回(制約の違反 計 0 件・目的値の食い違い 計 0 件・エラー 2 回)
- pdlp:6/8 回(制約の違反 計 155 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-noscale | 8/8 | 0.218 s | 0.987 s | 798 |
| 2 | wingopt-dense-inverse | 8/8 | 0.195 s | 1.015 s | 862 |
| 3 | wingopt | 8/8 | 0.217 s | 1.075 s | 862 |
| 4 | wingopt-noperturbation | 8/8 | 0.218 s | 1.110 s | 862 |
| 5 | wingopt-harris | 8/8 | 0.223 s | 1.119 s | 862 |
| 6 | highs | 8/8 | 0.339 s | 1.242 s | 941 |
| 7 | wingopt-mip | 8/8 | 0.319 s | 1.363 s | 862 |
| 8 | wingopt-noparallel-rows | 8/8 | 0.277 s | 1.370 s | 862 |
| 9 | wingopt-ipm | 8/8 | 0.256 s | 1.377 s | 18 |
| 10 | highs-ipm | 8/8 | 0.458 s | 1.385 s | 18 |
| 11 | wingopt-bound-flipping | 8/8 | 0.290 s | 1.458 s | 936 |
| 12 | wingopt-recompute | 8/8 | 0.303 s | 1.618 s | 862 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm-dense | 8/8 | 0.398 s | 2.286 s | 18 |
| 14 | glop | 8/8 | 0.451 s | 2.300 s | 2,013 |
| 15 | wingopt-ipm-rows | 8/8 | 0.701 s | 3.095 s | 18 |
| 16 | scip | 8/8 | 1.140 s | 4.395 s | 5,386 |
| 17 | wingopt-ipm-noparallel-rows | 8/8 | 0.845 s | 4.566 s | 18 |
| 18 | glpk | 8/8 | 1.297 s | 7.252 s | 2,689 |
| 19 | wingopt-largest-infeasibility | 8/8 | 1.295 s | 8.552 s | 7,541 |
| 20 | clp | 7/8 | 0.124 s | 3.405 s | 645 |
| 21 | wingopt-primal | 6/8 | 0.804 s | 12.9 s | 18,008 |
| 22 | glpk-ipm | 6/8 | 1.840 s | 16.2 s | - |
| 23 | cbc | 4/8 | 0.046 s | 16.6 s | 298 |
| 24 | pdlp-tight | 4/8 | 1.400 s | 24.8 s | 24,528 |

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

何種類もの原料を混ぜて 1 単位の製品を作るとき、各成分の含有量を決められた範囲に収めながら、原料費が最も安くなる配合の割合を決める問題です。原料ごとに多くの成分を含むため、制約行列が**密**な LP になります。内点法の正規方程式や、単体法の基底の分解の効率の差が出ます。(解説:[blending.md](../problems/blending.md))

![解の例](blending_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-noscale | wingopt | `mixture/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 8 |
| wingopt-dense-inverse | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✓最適 8 |
| wingopt | wingopt | `mixture/wingopt` | wingopt.lp | 既定 | ✓最適 8 |
| wingopt-noperturbation | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.dual_perturbation=False | ✓最適 8 |
| wingopt-harris | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.dual_ratio=harris | ✓最適 8 |
| highs | HiGHS | `mixture/highspy` | highs | 既定 | ✓最適 8 |
| wingopt-mip | wingopt | `mixture/wingopt` | wingopt.mip | 既定 | ✓最適 8 |
| wingopt-noparallel-rows | wingopt | `mixture/wingopt` | wingopt.lp | lp.presolve.parallel_rows=False | ✓最適 8 |
| wingopt-ipm | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 8 |
| highs-ipm | HiGHS | `mixture/highspy` | highs | solver=ipm | ✓最適 8 |
| wingopt-bound-flipping | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 8 |
| wingopt-recompute | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 8 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-ipm-dense | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 8 |
| glop | Google | `mixture/ortools` | glop | 既定 | ✓最適 8 |
| wingopt-ipm-rows | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 8 |
| scip | SCIP | `mixture/pyscipopt` | scip | 既定 | ✓最適 8 |
| wingopt-ipm-noparallel-rows | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.presolve.parallel_rows=False | ✓最適 8 |
| glpk | GLPK | `mixture/glpk` | glpk | 既定 | ✓最適 8 |
| wingopt-largest-infeasibility | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 8 |
| clp | COIN-OR | `mixture/ortools` | clp | 既定 | ✓最適 7 ✗検証で違反 1 |
| wingopt-primal | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 6 ✗解なし(時間切れ) 2 |
| glpk-ipm | GLPK | `mixture/glpk` | glpk | method=interior | ✓最適 6 ✗エラー 2 |
| cbc | COIN-OR | `mixture/pulp` | cbc | 既定 | ✓最適 4 ✗検証で違反 4 |
| pdlp-tight | Google | `mixture/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 4 ✗解なし(時間切れ) 4 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp | wingopt | `mixture/wingopt` | wingopt.cp | 既定 | —非対応 8 |
| wingopt-ls | wingopt | `mixture/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 8 |
| pdlp | Google | `mixture/ortools` | pdlp | 既定 | ✗検証で違反 6 ✗解なし(時間切れ) 2 |
| cpsat | Google | `mixture/cpsat` | cpsat | 既定 | —非対応 8 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](blending_lp/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](blending_lp/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](blending_lp/scaling.svg)

---

## 詳細:反復回数

![反復回数](blending_lp/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x50 | 1000x200 | 2000x400 | 3000x600 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-noscale | ✓ 4.70 ms(2/2) | ✓ 0.164 s(2/2) | ✓ 0.944 s(2/2) | ✓ 3.079 s(2/2) |
| wingopt-dense-inverse | ✓ 3.19 ms(2/2) | ✓ 0.143 s(2/2) | ✓ 0.993 s(2/2) | ✓ 3.196 s(2/2) |
| wingopt | ✓ 4.31 ms(2/2) | ✓ 0.144 s(2/2) | ✓ 1.048 s(2/2) | ✓ 3.408 s(2/2) |
| wingopt-noperturbation | ✓ 4.10 ms(2/2) | ✓ 0.144 s(2/2) | ✓ 1.083 s(2/2) | ✓ 3.544 s(2/2) |
| wingopt-harris | ✓ 4.22 ms(2/2) | ✓ 0.149 s(2/2) | ✓ 1.118 s(2/2) | ✓ 3.525 s(2/2) |
| highs | ✓ 0.011 s(2/2) | ✓ 0.247 s(2/2) | ✓ 1.328 s(2/2) | ✓ 3.734 s(2/2) |
| wingopt-mip | ✓ 7.36 ms(2/2) | ✓ 0.238 s(2/2) | ✓ 1.378 s(2/2) | ✓ 4.290 s(2/2) |
| wingopt-noparallel-rows | ✓ 5.22 ms(2/2) | ✓ 0.181 s(2/2) | ✓ 1.433 s(2/2) | ✓ 4.319 s(2/2) |
| wingopt-ipm | ✓ 4.06 ms(2/2) | ✓ 0.182 s(2/2) | ✓ 1.274 s(2/2) | ✓ 4.580 s(2/2) |
| highs-ipm | ✓ 0.022 s(2/2) | ✓ 0.322 s(2/2) | ✓ 1.495 s(2/2) | ✓ 4.122 s(2/2) |
| wingopt-bound-flipping | ✓ 4.36 ms(2/2) | ✓ 0.245 s(2/2) | ✓ 1.398 s(2/2) | ✓ 4.724 s(2/2) |
| wingopt-recompute | ✓ 5.33 ms(2/2) | ✓ 0.190 s(2/2) | ✓ 1.514 s(2/2) | ✓ 5.504 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x50 | 1000x200 | 2000x400 | 3000x600 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-ipm-dense | ✓ 5.17 ms(2/2) | ✓ 0.260 s(2/2) | ✓ 2.312 s(2/2) | ✓ 8.025 s(2/2) |
| glop | ✓ 7.96 ms(2/2) | ✓ 0.291 s(2/2) | ✓ 2.150 s(2/2) | ✓ 8.291 s(2/2) |
| wingopt-ipm-rows | ✓ 0.012 s(2/2) | ✓ 0.551 s(2/2) | ✓ 3.242 s(2/2) | ✓ 11.0 s(2/2) |
| scip | ✓ 0.018 s(2/2) | ✓ 1.103 s(2/2) | ✓ 6.251 s(2/2) | ✓ 13.7 s(2/2) |
| wingopt-ipm-noparallel-rows | ✓ 8.95 ms(2/2) | ✓ 0.621 s(2/2) | ✓ 5.081 s(2/2) | ✓ 18.1 s(2/2) |
| glpk | ✓ 0.012 s(2/2) | ✓ 0.768 s(2/2) | ✓ 8.852 s(2/2) | ✓ 33.6 s(2/2) |
| wingopt-largest-infeasibility | ✓ 7.59 ms(2/2) | ✓ 0.785 s(2/2) | ✓ 11.5 s(2/2) | ✓ 41.1 s(2/2) |
| clp | ✓ 4.67 ms(2/2) | ✓ 0.119 s(2/2) | ✓ 0.765 s(2/2) | △ 2.540 s(1/2) |
| wingopt-primal | ✓ 0.013 s(2/2) | ✓ 1.648 s(2/2) | ✓ 23.4 s(2/2) | ✗解なし(時間切れ) |
| glpk-ipm | ✓ 0.039 s(2/2) | ✓ 4.322 s(2/2) | ✓ 36.5 s(2/2) | ✗エラー |
| cbc | ✓ 0.011 s(2/2) | ✓ 0.195 s(2/2) | ✗検証で違反 | ✗検証で違反 |
| pdlp-tight | ✓ 0.106 s(2/2) | ✓ 18.6 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x50 | 1000x200 | 2000x400 | 3000x600 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-cp | —非対応 | —非対応 | —非対応 | —非対応 |
| wingopt-ls | —非対応 | —非対応 | —非対応 | —非対応 |
| pdlp | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 | ✗解なし(時間切れ) |
| cpsat | —非対応 | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:正しさの食い違い
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- pdlp | 200x50 | seed 0:制約の違反 14 件、目的値の食い違い 0 件
- pdlp | 200x50 | seed 1:制約の違反 14 件、目的値の食い違い 0 件
- pdlp | 1000x200 | seed 0:制約の違反 35 件、目的値の食い違い 0 件
- pdlp | 1000x200 | seed 1:制約の違反 41 件、目的値の食い違い 0 件
- cbc | 2000x400 | seed 0:制約の違反 6 件、目的値の食い違い 0 件
- pdlp | 2000x400 | seed 0:制約の違反 15 件、目的値の食い違い 0 件
- cbc | 2000x400 | seed 1:制約の違反 6 件、目的値の食い違い 0 件
- pdlp | 2000x400 | seed 1:制約の違反 36 件、目的値の食い違い 0 件
- cbc | 3000x600 | seed 0:制約の違反 3 件、目的値の食い違い 0 件
- clp | 3000x600 | seed 0:制約の違反 3 件、目的値の食い違い 0 件
- glpk-ipm | 3000x600 | seed 0:エラー(強制終了:壁時計 90 秒を超えた)
- cbc | 3000x600 | seed 1:制約の違反 18 件、目的値の食い違い 0 件
- glpk-ipm | 3000x600 | seed 1:エラー(強制終了:壁時計 90 秒を超えた)

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | blending |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 200x50・1000x200・2000x400・3000x600 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T06:47:44+00:00 〜 2026-11-11T07:27:26+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
