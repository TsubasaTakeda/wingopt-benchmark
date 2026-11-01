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

- 最も良い方式は clp(解けた数 12/12、時間の幾何平均 0.029 s)。
- wingopt で最も良いのは wingopt-nopresolve(解けた数 12/12、シフト付きの時間で clp の 2.6 倍)。
- 最も大きい 300x300 で最速は clp(0.223 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- wingopt-ipm-affine:7/12 回(制約の違反 計 358 件・目的値の食い違い 計 0 件・エラー 0 回)
- pdlp:11/12 回(制約の違反 計 267 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | clp | 12/12 | 0.029 s | 0.076 s | 477 |
| 2 | highs | 12/12 | 0.056 s | 0.133 s | 480 |
| 3 | wingopt-nopresolve | 12/12 | 0.054 s | 0.195 s | 413 |
| 4 | wingopt-noscale | 12/12 | 0.056 s | 0.198 s | 413 |
| 5 | wingopt-equilibration | 12/12 | 0.056 s | 0.198 s | 413 |
| 6 | cbc | 12/12 | 0.090 s | 0.199 s | 456 |
| 7 | wingopt-ipm | 12/12 | 0.055 s | 0.203 s | 17 |
| 8 | wingopt | 12/12 | 0.057 s | 0.204 s | 413 |
| 9 | wingopt-ipm-path | 12/12 | 0.069 s | 0.284 s | 30 |
| 10 | wingopt-ipm-ones | 12/12 | 0.085 s | 0.306 s | 28 |
| 11 | highs-ipm | 12/12 | 0.149 s | 0.347 s | 19 |
| 12 | glop | 12/12 | 0.095 s | 0.366 s | 1,063 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | glpk | 12/12 | 0.125 s | 0.540 s | 1,071 |
| 14 | glpk-ipm | 12/12 | 0.134 s | 0.646 s | - |
| 15 | wingopt-primal | 12/12 | 0.126 s | 0.705 s | 7,776 |
| 16 | scip | 12/12 | 0.283 s | 0.764 s | 624 |
| 17 | wingopt-primal-update | 12/12 | 0.176 s | 1.070 s | 7,776 |
| 18 | pdlp-tight | 12/12 | 0.704 s | 1.665 s | 1,605 |
| 19 | cpsat | 12/12 | 1.366 s | 3.792 s | - |
| 20 | wingopt-primal-dantzig | 12/12 | 1.171 s | 5.903 s | 16,448 |
| 21 | wingopt-primal-devex | 11/12 | 1.425 s | 8.894 s | 14,121 |
| 22 | wingopt-ipm-affine | 5/12 | 0.066 s | 21.6 s | 56 |
| 23 | pdlp | 1/12 | 0.042 s | 49.5 s | 960 |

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
| wingopt-nopresolve | wingopt | `route/wingopt` | wingopt.lp | lp.presolve=False | ✓最適 12 |
| wingopt-noscale | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 12 |
| wingopt-equilibration | wingopt | `route/wingopt` | wingopt.lp | lp.scaling=equilibration | ✓最適 12 |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 12 |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 12 |
| wingopt | wingopt | `route/wingopt` | wingopt.lp | 既定 | ✓最適 12 |
| wingopt-ipm-path | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=path_following | ✓最適 12 |
| wingopt-ipm-ones | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.starting_point=ones | ✓最適 12 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 12 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 12 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 12 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 12 |
| wingopt-primal | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 12 |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 12 |
| wingopt-primal-update | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.reduced_costs=update | ✓最適 12 |
| pdlp-tight | Google | `route/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 12 |
| cpsat | Google | `route/cpsat` | cpsat | 既定 | ✓最適 12 |
| wingopt-primal-dantzig | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=dantzig | ✓最適 12 |
| wingopt-primal-devex | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal, lp.simplex.pricing=devex | ✓最適 11 ✗解なし(時間切れ) 1 |
| wingopt-ipm-affine | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.method=affine_scaling | ✗検証で違反 7 ✓最適 5 |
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
| clp | ✓ 3.76 ms(3/3) | ✓ 0.012 s(3/3) | ✓ 0.068 s(3/3) | ✓ 0.221 s(3/3) |
| highs | ✓ 7.89 ms(3/3) | ✓ 0.028 s(3/3) | ✓ 0.125 s(3/3) | ✓ 0.366 s(3/3) |
| wingopt-nopresolve | ✓ 3.60 ms(3/3) | ✓ 0.021 s(3/3) | ✓ 0.188 s(3/3) | ✓ 0.577 s(3/3) |
| wingopt-noscale | ✓ 4.09 ms(3/3) | ✓ 0.022 s(3/3) | ✓ 0.191 s(3/3) | ✓ 0.585 s(3/3) |
| wingopt-equilibration | ✓ 3.93 ms(3/3) | ✓ 0.022 s(3/3) | ✓ 0.197 s(3/3) | ✓ 0.580 s(3/3) |
| cbc | ✓ 0.014 s(3/3) | ✓ 0.047 s(3/3) | ✓ 0.177 s(3/3) | ✓ 0.555 s(3/3) |
| wingopt-ipm | ✓ 3.64 ms(3/3) | ✓ 0.026 s(3/3) | ✓ 0.144 s(3/3) | ✓ 0.649 s(3/3) |
| wingopt | ✓ 3.97 ms(3/3) | ✓ 0.023 s(3/3) | ✓ 0.201 s(3/3) | ✓ 0.596 s(3/3) |
| wingopt-ipm-path | ✓ 4.49 ms(3/3) | ✓ 0.025 s(3/3) | ✓ 0.226 s(3/3) | ✓ 0.904 s(3/3) |
| wingopt-ipm-ones | ✓ 4.66 ms(3/3) | ✓ 0.044 s(3/3) | ✓ 0.267 s(3/3) | ✓ 0.929 s(3/3) |
| highs-ipm | ✓ 0.019 s(3/3) | ✓ 0.075 s(3/3) | ✓ 0.365 s(3/3) | ✓ 0.949 s(3/3) |
| glop | ✓ 7.26 ms(3/3) | ✓ 0.038 s(3/3) | ✓ 0.249 s(3/3) | ✓ 1.184 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| glpk | ✓ 7.55 ms(3/3) | ✓ 0.049 s(3/3) | ✓ 0.363 s(3/3) | ✓ 1.821 s(3/3) |
| glpk-ipm | ✓ 6.69 ms(3/3) | ✓ 0.048 s(3/3) | ✓ 0.467 s(3/3) | ✓ 2.160 s(3/3) |
| wingopt-primal | ✓ 4.40 ms(3/3) | ✓ 0.044 s(3/3) | ✓ 0.547 s(3/3) | ✓ 2.387 s(3/3) |
| scip | ✓ 0.024 s(3/3) | ✓ 0.163 s(3/3) | ✓ 0.722 s(3/3) | ✓ 2.257 s(3/3) |
| wingopt-primal-update | ✓ 5.98 ms(3/3) | ✓ 0.060 s(3/3) | ✓ 0.680 s(3/3) | ✓ 3.963 s(3/3) |
| pdlp-tight | ✓ 0.081 s(3/3) | ✓ 0.296 s(3/3) | ✓ 2.548 s(3/3) | ✓ 4.013 s(3/3) |
| cpsat | ✓ 0.123 s(3/3) | ✓ 0.532 s(3/3) | ✓ 3.840 s(3/3) | ✓ 13.8 s(3/3) |
| wingopt-primal-dantzig | ✓ 0.029 s(3/3) | ✓ 0.393 s(3/3) | ✓ 5.628 s(3/3) | ✓ 29.3 s(3/3) |
| wingopt-primal-devex | ✓ 0.047 s(3/3) | ✓ 0.638 s(3/3) | ✓ 9.313 s(3/3) | △ 48.0 s(2/3) |
| wingopt-ipm-affine | △ 6.49 ms(2/3) | △ 0.049 s(1/3) | △ 0.360 s(1/3) | △ 1.739 s(1/3) |
| pdlp | △ 0.042 s(1/3) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |

---

<!-- _class: dense -->

## 詳細:正しさの食い違い(1/2)
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- pdlp | 50x50 | seed 0:制約の違反 5 件、目的値の食い違い 0 件
- wingopt-ipm-affine | 50x50 | seed 2:制約の違反 3 件、目的値の食い違い 0 件
- pdlp | 50x50 | seed 2:制約の違反 25 件、目的値の食い違い 0 件
- wingopt-ipm-affine | 100x100 | seed 0:制約の違反 17 件、目的値の食い違い 0 件
- pdlp | 100x100 | seed 0:制約の違反 13 件、目的値の食い違い 0 件
- wingopt-ipm-affine | 100x100 | seed 1:制約の違反 32 件、目的値の食い違い 0 件
- pdlp | 100x100 | seed 1:制約の違反 18 件、目的値の食い違い 0 件
- pdlp | 100x100 | seed 2:制約の違反 23 件、目的値の食い違い 0 件
- pdlp | 200x200 | seed 0:制約の違反 1 件、目的値の食い違い 0 件
- wingopt-ipm-affine | 200x200 | seed 1:制約の違反 42 件、目的値の食い違い 0 件
- pdlp | 200x200 | seed 1:制約の違反 44 件、目的値の食い違い 0 件
- wingopt-ipm-affine | 200x200 | seed 2:制約の違反 115 件、目的値の食い違い 0 件
- pdlp | 200x200 | seed 2:制約の違反 22 件、目的値の食い違い 0 件
- wingopt-ipm-affine | 300x300 | seed 0:制約の違反 126 件、目的値の食い違い 0 件
- pdlp | 300x300 | seed 0:制約の違反 46 件、目的値の食い違い 0 件
- pdlp | 300x300 | seed 1:制約の違反 29 件、目的値の食い違い 0 件

---

<!-- _class: dense -->

## 詳細:正しさの食い違い(2/2)
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- wingopt-ipm-affine | 300x300 | seed 2:制約の違反 23 件、目的値の食い違い 0 件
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
| 実行した期間 | 2026-11-01T07:02:46+00:00 〜 2026-11-01T12:15:34+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 0740ce7acb49f93d9909669e4f2f795006c6608f+dirty(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `1cbc367f5c3cecccdfbfdcda1cf053febcf94f4d+dirty`・wingopt `0740ce7acb49f93d9909669e4f2f795006c6608f+dirty(release)` |
