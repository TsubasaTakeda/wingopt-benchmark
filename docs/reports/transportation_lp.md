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

- 最も良い方式は clp(解けた数 12/12、時間の幾何平均 0.023 s)。
- wingopt で最も良いのは wingopt-ipm(解けた数 12/12、シフト付きの時間で clp の 4.4 倍)。
- 最も大きい 300x300 で最速は clp(0.116 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- wingopt-ipm-affine:1/12 回(制約の違反 計 0 件・目的値の食い違い 計 0 件・エラー 1 回)
- pdlp:11/12 回(制約の違反 計 267 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | clp | 12/12 | 0.023 s | 0.047 s | 477 |
| 2 | highs | 12/12 | 0.050 s | 0.100 s | 480 |
| 3 | cbc | 12/12 | 0.079 s | 0.148 s | 456 |
| 4 | wingopt-ipm | 12/12 | 0.066 s | 0.208 s | 17 |
| 5 | wingopt-nopresolve | 12/12 | 0.069 s | 0.247 s | 413 |
| 6 | glop | 12/12 | 0.085 s | 0.248 s | 1,063 |
| 7 | wingopt-noscale | 12/12 | 0.070 s | 0.249 s | 413 |
| 8 | wingopt | 12/12 | 0.074 s | 0.251 s | 413 |
| 9 | wingopt-equilibration | 12/12 | 0.076 s | 0.274 s | 413 |
| 10 | highs-ipm | 12/12 | 0.136 s | 0.282 s | 19 |
| 11 | wingopt-ipm-path | 12/12 | 0.082 s | 0.292 s | 30 |
| 12 | wingopt-ipm-ones | 12/12 | 0.092 s | 0.315 s | 28 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | glpk | 12/12 | 0.116 s | 0.393 s | 1,071 |
| 14 | glpk-ipm | 12/12 | 0.110 s | 0.411 s | - |
| 15 | scip | 12/12 | 0.228 s | 0.577 s | 624 |
| 16 | wingopt-primal | 12/12 | 0.156 s | 0.872 s | 7,776 |
| 17 | pdlp-tight | 12/12 | 0.444 s | 0.996 s | 1,605 |
| 18 | wingopt-primal-update | 12/12 | 0.214 s | 1.240 s | 7,776 |
| 19 | cpsat | 12/12 | 1.210 s | 2.746 s | - |
| 20 | wingopt-primal-dantzig | 12/12 | 1.475 s | 6.959 s | 16,448 |
| 21 | wingopt-ipm-affine | 11/12 | 0.143 s | 2.454 s | 73 |
| 22 | wingopt-primal-devex | 10/12 | 1.239 s | 10.3 s | 11,569 |
| 23 | pdlp | 1/12 | 0.046 s | 49.5 s | 960 |

---


## 問題

複数の工場から複数の店へ、需要を満たしながら輸送費が最も安くなるように運ぶ量を決める問題です。変数がすべて連続の LP(線形計画問題)で、LP ソルバーの速さを比べるのに使います。(解説:[transportation.md](../problems/transportation.md))

![解の例](transportation_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| clp | COIN-OR | `route/ortools` | clp | 既定 | ✓最適 12 |
| highs | HiGHS | `route/highspy` | highs | 既定 | ✓最適 12 |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 12 |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 12 |
| wingopt-nopresolve | wingopt | `route/wingopt` | wingopt.lp | lp.presolve=False | ✓最適 12 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 12 |
| wingopt-noscale | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 12 |
| wingopt | wingopt | `route/wingopt` | wingopt.lp | 既定 | ✓最適 12 |
| wingopt-equilibration | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=equilibration | ✓最適 12 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 12 |
| wingopt-ipm-path | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=path_following | ✓最適 12 |
| wingopt-ipm-ones | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.starting_point=ones | ✓最適 12 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 12 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 12 |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 12 |
| wingopt-primal | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 12 |
| pdlp-tight | Google | `route/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 12 |
| wingopt-primal-update | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.reduced_costs=update | ✓最適 12 |
| cpsat | Google | `route/cpsat` | cpsat | 既定 | ✓最適 12 |
| wingopt-primal-dantzig | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=dantzig | ✓最適 12 |
| wingopt-ipm-affine | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=affine_scaling | ✓最適 8 ✓最適(誤差を申告) 3 ✗エラー 1 |
| wingopt-primal-devex | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=devex | ✓最適 10 ✗解なし(時間切れ) 2 |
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

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| clp | ✓ 3.49 ms(3/3) | ✓ 0.011 s(3/3) | ✓ 0.059 s(3/3) | ✓ 0.116 s(3/3) |
| highs | ✓ 8.44 ms(3/3) | ✓ 0.025 s(3/3) | ✓ 0.116 s(3/3) | ✓ 0.252 s(3/3) |
| cbc | ✓ 0.013 s(3/3) | ✓ 0.048 s(3/3) | ✓ 0.168 s(3/3) | ✓ 0.365 s(3/3) |
| wingopt-ipm | ✓ 5.92 ms(3/3) | ✓ 0.030 s(3/3) | ✓ 0.166 s(3/3) | ✓ 0.640 s(3/3) |
| wingopt-nopresolve | ✓ 4.51 ms(3/3) | ✓ 0.027 s(3/3) | ✓ 0.258 s(3/3) | ✓ 0.708 s(3/3) |
| glop | ✓ 8.04 ms(3/3) | ✓ 0.039 s(3/3) | ✓ 0.233 s(3/3) | ✓ 0.727 s(3/3) |
| wingopt-noscale | ✓ 4.90 ms(3/3) | ✓ 0.028 s(3/3) | ✓ 0.238 s(3/3) | ✓ 0.738 s(3/3) |
| wingopt | ✓ 5.02 ms(3/3) | ✓ 0.033 s(3/3) | ✓ 0.250 s(3/3) | ✓ 0.730 s(3/3) |
| wingopt-equilibration | ✓ 4.92 ms(3/3) | ✓ 0.028 s(3/3) | ✓ 0.328 s(3/3) | ✓ 0.750 s(3/3) |
| highs-ipm | ✓ 0.019 s(3/3) | ✓ 0.078 s(3/3) | ✓ 0.310 s(3/3) | ✓ 0.734 s(3/3) |
| wingopt-ipm-path | ✓ 5.88 ms(3/3) | ✓ 0.031 s(3/3) | ✓ 0.274 s(3/3) | ✓ 0.877 s(3/3) |
| wingopt-ipm-ones | ✓ 5.46 ms(3/3) | ✓ 0.045 s(3/3) | ✓ 0.322 s(3/3) | ✓ 0.903 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| glpk | ✓ 8.80 ms(3/3) | ✓ 0.049 s(3/3) | ✓ 0.342 s(3/3) | ✓ 1.213 s(3/3) |
| glpk-ipm | ✓ 6.91 ms(3/3) | ✓ 0.046 s(3/3) | ✓ 0.373 s(3/3) | ✓ 1.264 s(3/3) |
| scip | ✓ 0.026 s(3/3) | ✓ 0.106 s(3/3) | ✓ 0.586 s(3/3) | ✓ 1.664 s(3/3) |
| wingopt-primal | ✓ 5.42 ms(3/3) | ✓ 0.056 s(3/3) | ✓ 0.654 s(3/3) | ✓ 3.033 s(3/3) |
| pdlp-tight | ✓ 0.058 s(3/3) | ✓ 0.199 s(3/3) | ✓ 1.311 s(3/3) | ✓ 2.552 s(3/3) |
| wingopt-primal-update | ✓ 7.24 ms(3/3) | ✓ 0.074 s(3/3) | ✓ 0.857 s(3/3) | ✓ 4.579 s(3/3) |
| cpsat | ✓ 0.136 s(3/3) | ✓ 0.593 s(3/3) | ✓ 3.153 s(3/3) | ✓ 8.439 s(3/3) |
| wingopt-primal-dantzig | ✓ 0.037 s(3/3) | ✓ 0.497 s(3/3) | ✓ 7.130 s(3/3) | ✓ 35.8 s(3/3) |
| wingopt-ipm-affine | ✓ 9.53 ms(3/3) | ✓ 0.071 s(3/3) | ✓ 0.618 s(3/3) | △ 2.653 s(2/3) |
| wingopt-primal-devex | ✓ 0.055 s(3/3) | ✓ 0.776 s(3/3) | ✓ 12.4 s(3/3) | △ 58.6 s(1/3) |
| pdlp | △ 0.046 s(1/3) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |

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
- wingopt-ipm-affine | 300x300 | seed 1:エラー(解が上下限か制約を最大 1.1e-4(相対 1.2e-6)破ります。最適とは申告しません(許容は相対 1e-6))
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
| 実行した期間 | 2026-11-01T15:38:52+00:00 〜 2026-11-01T17:15:39+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 306ae9b1c883a37142930bc059212c9b3054c0a7(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `5501190f951b515bd0e9c4e238403f3f99550a45+dirty`・wingopt `306ae9b1c883a37142930bc059212c9b3054c0a7(release)` |
