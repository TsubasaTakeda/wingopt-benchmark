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

- 最も良い方式は clp(解けた数 3/3、時間の幾何平均 1.949 s)。
- wingopt で最も良いのは wingopt-largest-infeasibility(解けた数 3/3、シフト付きの時間で clp の 1.1 倍)。
- 最も大きい 1500x1500 で最速は clp(6.764 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:3/3 回(制約の違反 計 240 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | clp | 3/3 | 1.949 s | 3.031 s | 3,189 |
| 2 | wingopt-largest-infeasibility | 3/3 | 1.874 s | 3.238 s | 2,749 |
| 3 | wingopt | 3/3 | 2.215 s | 3.933 s | 2,685 |
| 4 | wingopt-noparallel-rows | 3/3 | 2.225 s | 3.950 s | 2,685 |
| 5 | wingopt-bound-flipping | 3/3 | 2.245 s | 3.966 s | 2,685 |
| 6 | wingopt-mip | 3/3 | 2.212 s | 4.092 s | 2,685 |
| 7 | highs | 3/3 | 3.277 s | 4.650 s | 3,004 |
| 8 | wingopt-recompute | 3/3 | 3.022 s | 5.003 s | 2,685 |
| 9 | cbc | 3/3 | 3.871 s | 5.194 s | 2,892 |
| 10 | highs-ipm | 3/3 | 12.3 s | 16.1 s | 31 |
| 11 | wingopt-ipm-noparallel-rows | 3/3 | 13.5 s | 18.5 s | 28 |
| 12 | wingopt-ipm-rows | 3/3 | 13.7 s | 18.8 s | 28 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm | 3/3 | 14.0 s | 18.9 s | 28 |
| 14 | wingopt-dense-inverse | 3/3 | 16.8 s | 23.2 s | 2,685 |
| 15 | wingopt-ipm-dense | 3/3 | 17.4 s | 23.8 s | 28 |
| 16 | glop | 3/3 | 25.6 s | 33.3 s | 8,223 |
| 17 | scip | 3/3 | 32.0 s | 35.8 s | 4,301 |
| 18 | pdlp-tight | 3/3 | 47.9 s | 52.4 s | 2,325 |
| 19 | glpk | 3/3 | 51.3 s | 63.6 s | 9,201 |
| 20 | glpk-ipm | 2/3 | 21.9 s | 64.7 s | - |
| 21 | wingopt-primal | 1/3 | 30.5 s | 147.3 s | 50,486 |
| 22 | cpsat | 1/3 | 36.6 s | 154.8 s | - |
| 23 | pdlp | 0/3 | - | 300.0 s | - |

---


## 問題

複数の工場から複数の店へ、需要を満たしながら輸送費が最も安くなるように運ぶ量を決める問題です。変数がすべて連続の LP(線形計画問題)で、LP ソルバーの速さを比べるのに使います。(解説:[transportation.md](../problems/transportation.md))

![解の例](transportation_lp_large/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| clp | COIN-OR | `route/ortools` | clp | 既定 | ✓最適 3 |
| wingopt-largest-infeasibility | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 3 |
| wingopt | wingopt | `route/wingopt` | wingopt.lp | 既定 | ✓最適 3 |
| wingopt-noparallel-rows | wingopt | `route/wingopt` | wingopt.lp | lp.presolve.parallel_rows=False | ✓最適 3 |
| wingopt-bound-flipping | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 3 |
| wingopt-mip | wingopt | `route/wingopt` | wingopt.mip | 既定 | ✓最適 3 |
| highs | HiGHS | `route/highspy` | highs | 既定 | ✓最適 3 |
| wingopt-recompute | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 3 |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 3 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 3 |
| wingopt-ipm-noparallel-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.presolve.parallel_rows=False | ✓最適 3 |
| wingopt-ipm-rows | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 3 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 3 |
| wingopt-dense-inverse | wingopt | `route/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✓最適 3 |
| wingopt-ipm-dense | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 3 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 3 |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 3 |
| pdlp-tight | Google | `route/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 3 |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 3 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 2 ✗時間超過 1 |
| wingopt-primal | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✗解なし(時間切れ) 2 ✓最適 1 |
| cpsat | Google | `route/cpsat` | cpsat | 既定 | ✗解なし(時間切れ) 2 ✓最適 1 |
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

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 500x500 | 1000x1000 | 1500x1500 |
| --- | ---: | ---: | ---: |
| clp | ✓ 0.408 s(1/1) | ✓ 2.684 s(1/1) | ✓ 6.764 s(1/1) |
| wingopt-largest-infeasibility | ✓ 0.356 s(1/1) | ✓ 2.215 s(1/1) | ✓ 8.339 s(1/1) |
| wingopt | ✓ 0.382 s(1/1) | ✓ 2.713 s(1/1) | ✓ 10.5 s(1/1) |
| wingopt-noparallel-rows | ✓ 0.375 s(1/1) | ✓ 2.817 s(1/1) | ✓ 10.4 s(1/1) |
| wingopt-bound-flipping | ✓ 0.387 s(1/1) | ✓ 2.775 s(1/1) | ✓ 10.5 s(1/1) |
| wingopt-mip | ✓ 0.355 s(1/1) | ✓ 2.708 s(1/1) | ✓ 11.3 s(1/1) |
| highs | ✓ 0.797 s(1/1) | ✓ 4.199 s(1/1) | ✓ 10.5 s(1/1) |
| wingopt-recompute | ✓ 0.560 s(1/1) | ✓ 3.683 s(1/1) | ✓ 13.4 s(1/1) |
| cbc | ✓ 1.037 s(1/1) | ✓ 5.004 s(1/1) | ✓ 11.2 s(1/1) |
| highs-ipm | ✓ 2.657 s(1/1) | ✓ 15.0 s(1/1) | ✓ 46.6 s(1/1) |
| wingopt-ipm-noparallel-rows | ✓ 2.378 s(1/1) | ✓ 18.1 s(1/1) | ✓ 56.7 s(1/1) |
| wingopt-ipm-rows | ✓ 2.377 s(1/1) | ✓ 19.1 s(1/1) | ✓ 56.1 s(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 500x500 | 1000x1000 | 1500x1500 |
| --- | ---: | ---: | ---: |
| wingopt-ipm | ✓ 2.593 s(1/1) | ✓ 18.8 s(1/1) | ✓ 56.5 s(1/1) |
| wingopt-dense-inverse | ✓ 2.635 s(1/1) | ✓ 22.5 s(1/1) | ✓ 79.5 s(1/1) |
| wingopt-ipm-dense | ✓ 2.806 s(1/1) | ✓ 23.2 s(1/1) | ✓ 80.8 s(1/1) |
| glop | ✓ 4.034 s(1/1) | ✓ 34.6 s(1/1) | ✓ 119.6 s(1/1) |
| scip | ✓ 8.672 s(1/1) | ✓ 49.4 s(1/1) | ✓ 76.7 s(1/1) |
| pdlp-tight | ✓ 13.4 s(1/1) | ✓ 52.7 s(1/1) | ✓ 155.9 s(1/1) |
| glpk | ✓ 6.677 s(1/1) | ✓ 71.3 s(1/1) | ✓ 284.1 s(1/1) |
| glpk-ipm | ✓ 6.840 s(1/1) | ✓ 69.8 s(1/1) | ✗時間超過 |
| wingopt-primal | ✓ 30.5 s(1/1) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| cpsat | ✓ 36.6 s(1/1) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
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
| 実行した期間 | 2026-11-02T16:46:55+00:00 〜 2026-11-02T17:51:05+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cc139c45dc61da38b77d1ec870825d89bbe2c4a9(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `8b9072dda396d890daf53fe44427ad0b0b63f30c+dirty`・wingopt `cc139c45dc61da38b77d1ec870825d89bbe2c4a9(release)` |
