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

- 最も良い方式は wingopt-noscale(解けた数 8/8、時間の幾何平均 0.181 s)。
- wingopt の wingopt-noscale が最も良い方式。
- 最も大きい 3000x600 で最速は clp(2.371 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- cbc:4/8 回(制約の違反 計 33 件・目的値の食い違い 計 0 件・エラー 0 回)
- clp:1/8 回(制約の違反 計 3 件・目的値の食い違い 計 0 件・エラー 0 回)
- glpk-ipm:2/8 回(制約の違反 計 0 件・目的値の食い違い 計 0 件・エラー 2 回)
- pdlp:6/8 回(制約の違反 計 155 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-noscale | 8/8 | 0.181 s | 0.835 s | 798 |
| 2 | wingopt | 8/8 | 0.213 s | 0.925 s | 862 |
| 3 | wingopt-dense-inverse | 8/8 | 0.183 s | 0.931 s | 862 |
| 4 | highs | 8/8 | 0.309 s | 1.135 s | 941 |
| 5 | wingopt-mip | 8/8 | 0.249 s | 1.144 s | 862 |
| 6 | wingopt-noparallel-rows | 8/8 | 0.263 s | 1.157 s | 862 |
| 7 | wingopt-bound-flipping | 8/8 | 0.245 s | 1.205 s | 936 |
| 8 | highs-ipm | 8/8 | 0.410 s | 1.242 s | 18 |
| 9 | wingopt-ipm | 8/8 | 0.231 s | 1.362 s | 18 |
| 10 | wingopt-recompute | 8/8 | 0.270 s | 1.381 s | 862 |
| 11 | wingopt-ipm-dense | 8/8 | 0.343 s | 1.820 s | 18 |
| 12 | glop | 8/8 | 0.429 s | 2.202 s | 2,013 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm-rows | 8/8 | 0.580 s | 2.843 s | 18 |
| 14 | scip | 8/8 | 1.094 s | 4.091 s | 5,386 |
| 15 | wingopt-ipm-noparallel-rows | 8/8 | 0.818 s | 4.341 s | 18 |
| 16 | glpk | 8/8 | 1.195 s | 6.817 s | 2,689 |
| 17 | wingopt-largest-infeasibility | 8/8 | 1.251 s | 7.702 s | 7,541 |
| 18 | clp | 7/8 | 0.118 s | 3.358 s | 645 |
| 19 | wingopt-primal | 6/8 | 0.741 s | 12.2 s | 18,008 |
| 20 | glpk-ipm | 6/8 | 1.759 s | 15.6 s | - |
| 21 | cbc | 4/8 | 0.046 s | 16.6 s | 298 |
| 22 | pdlp-tight | 4/8 | 1.383 s | 24.3 s | 24,528 |
| 23 | pdlp | 0/8 | - | 60.0 s | - |
| 24 | cpsat | 0/8 | - | 60.0 s | - |

---


## 問題

何種類もの原料を混ぜて 1 単位の製品を作るとき、各成分の含有量を決められた範囲に収めながら、原料費が最も安くなる配合の割合を決める問題です。原料ごとに多くの成分を含むため、制約行列が**密**な LP になります。内点法の正規方程式や、単体法の基底の分解の効率の差が出ます。(解説:[blending.md](../problems/blending.md))

![解の例](blending_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-noscale | wingopt | `mixture/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 8 |
| wingopt | wingopt | `mixture/wingopt` | wingopt.lp | 既定 | ✓最適 8 |
| wingopt-dense-inverse | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✓最適 8 |
| highs | HiGHS | `mixture/highspy` | highs | 既定 | ✓最適 8 |
| wingopt-mip | wingopt | `mixture/wingopt` | wingopt.mip | 既定 | ✓最適 8 |
| wingopt-noparallel-rows | wingopt | `mixture/wingopt` | wingopt.lp | lp.presolve.parallel_rows=False | ✓最適 8 |
| wingopt-bound-flipping | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 8 |
| highs-ipm | HiGHS | `mixture/highspy` | highs | solver=ipm | ✓最適 8 |
| wingopt-ipm | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 8 |
| wingopt-recompute | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 8 |
| wingopt-ipm-dense | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 8 |
| glop | Google | `mixture/ortools` | glop | 既定 | ✓最適 8 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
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

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x50 | 1000x200 | 2000x400 | 3000x600 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-noscale | ✓ 3.56 ms(2/2) | ✓ 0.141 s(2/2) | ✓ 0.852 s(2/2) | ✓ 2.510 s(2/2) |
| wingopt | ✓ 5.59 ms(2/2) | ✓ 0.138 s(2/2) | ✓ 0.937 s(2/2) | ✓ 2.830 s(2/2) |
| wingopt-dense-inverse | ✓ 3.30 ms(2/2) | ✓ 0.130 s(2/2) | ✓ 0.904 s(2/2) | ✓ 2.914 s(2/2) |
| highs | ✓ 0.011 s(2/2) | ✓ 0.210 s(2/2) | ✓ 1.213 s(2/2) | ✓ 3.405 s(2/2) |
| wingopt-mip | ✓ 5.43 ms(2/2) | ✓ 0.170 s(2/2) | ✓ 1.164 s(2/2) | ✓ 3.571 s(2/2) |
| wingopt-noparallel-rows | ✓ 5.81 ms(2/2) | ✓ 0.196 s(2/2) | ✓ 1.171 s(2/2) | ✓ 3.581 s(2/2) |
| wingopt-bound-flipping | ✓ 4.36 ms(2/2) | ✓ 0.179 s(2/2) | ✓ 1.242 s(2/2) | ✓ 3.740 s(2/2) |
| highs-ipm | ✓ 0.018 s(2/2) | ✓ 0.329 s(2/2) | ✓ 1.373 s(2/2) | ✓ 3.571 s(2/2) |
| wingopt-ipm | ✓ 3.49 ms(2/2) | ✓ 0.148 s(2/2) | ✓ 1.196 s(2/2) | ✓ 4.642 s(2/2) |
| wingopt-recompute | ✓ 4.85 ms(2/2) | ✓ 0.182 s(2/2) | ✓ 1.341 s(2/2) | ✓ 4.511 s(2/2) |
| wingopt-ipm-dense | ✓ 4.85 ms(2/2) | ✓ 0.261 s(2/2) | ✓ 1.784 s(2/2) | ✓ 6.120 s(2/2) |
| glop | ✓ 7.83 ms(2/2) | ✓ 0.271 s(2/2) | ✓ 2.017 s(2/2) | ✓ 7.936 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x50 | 1000x200 | 2000x400 | 3000x600 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-ipm-rows | ✓ 9.26 ms(2/2) | ✓ 0.404 s(2/2) | ✓ 2.979 s(2/2) | ✓ 10.1 s(2/2) |
| scip | ✓ 0.019 s(2/2) | ✓ 1.009 s(2/2) | ✓ 5.888 s(2/2) | ✓ 12.5 s(2/2) |
| wingopt-ipm-noparallel-rows | ✓ 8.54 ms(2/2) | ✓ 0.657 s(2/2) | ✓ 4.722 s(2/2) | ✓ 16.9 s(2/2) |
| glpk | ✓ 0.011 s(2/2) | ✓ 0.693 s(2/2) | ✓ 8.367 s(2/2) | ✓ 30.7 s(2/2) |
| wingopt-largest-infeasibility | ✓ 7.15 ms(2/2) | ✓ 0.994 s(2/2) | ✓ 9.864 s(2/2) | ✓ 34.9 s(2/2) |
| clp | ✓ 4.55 ms(2/2) | ✓ 0.116 s(2/2) | ✓ 0.691 s(2/2) | △ 2.371 s(1/2) |
| wingopt-primal | ✓ 0.013 s(2/2) | ✓ 1.557 s(2/2) | ✓ 20.0 s(2/2) | ✗解なし(時間切れ) |
| glpk-ipm | ✓ 0.040 s(2/2) | ✓ 4.097 s(2/2) | ✓ 33.6 s(2/2) | ✗エラー |
| cbc | ✓ 0.012 s(2/2) | ✓ 0.186 s(2/2) | ✗検証で違反 | ✗検証で違反 |
| pdlp-tight | ✓ 0.113 s(2/2) | ✓ 16.9 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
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
| 実行した期間 | 2026-11-02T16:13:23+00:00 〜 2026-11-02T16:46:44+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cc139c45dc61da38b77d1ec870825d89bbe2c4a9(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `8b9072dda396d890daf53fe44427ad0b0b63f30c+dirty`・wingopt `cc139c45dc61da38b77d1ec870825d89bbe2c4a9(release)` |
