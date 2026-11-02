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

- 最も良い方式は highs(解けた数 8/8、時間の幾何平均 0.335 s)。
- wingopt で最も良いのは wingopt-dense-inverse(解けた数 8/8、シフト付きの時間で highs の 1.4 倍)。
- 最も大きい 3000x600 で最速は clp(2.365 s)。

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
| 1 | highs | 8/8 | 0.335 s | 1.174 s | 941 |
| 2 | highs-ipm | 8/8 | 0.409 s | 1.259 s | 18 |
| 3 | wingopt-dense-inverse | 8/8 | 0.286 s | 1.664 s | 862 |
| 4 | glop | 8/8 | 0.453 s | 2.290 s | 2,013 |
| 5 | wingopt-noscale | 8/8 | 0.359 s | 2.493 s | 798 |
| 6 | wingopt-mip | 8/8 | 0.384 s | 2.709 s | 862 |
| 7 | wingopt | 8/8 | 0.399 s | 2.791 s | 862 |
| 8 | wingopt-bound-flipping | 8/8 | 0.419 s | 2.844 s | 951 |
| 9 | wingopt-recompute | 8/8 | 0.518 s | 3.377 s | 862 |
| 10 | scip | 8/8 | 1.166 s | 4.270 s | 5,386 |
| 11 | wingopt-ipm | 8/8 | 0.834 s | 4.544 s | 18 |
| 12 | wingopt-ipm-dense | 8/8 | 1.205 s | 6.290 s | 18 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | glpk | 8/8 | 1.261 s | 6.978 s | 2,689 |
| 14 | wingopt-ipm-rows | 8/8 | 2.041 s | 9.317 s | 18 |
| 15 | clp | 7/8 | 0.123 s | 3.409 s | 645 |
| 16 | glpk-ipm | 6/8 | 1.841 s | 15.9 s | - |
| 17 | wingopt-largest-infeasibility | 6/8 | 0.866 s | 16.5 s | 4,320 |
| 18 | cbc | 4/8 | 0.048 s | 16.6 s | 298 |
| 19 | wingopt-primal | 4/8 | 0.288 s | 19.5 s | 4,873 |
| 20 | pdlp-tight | 4/8 | 1.351 s | 24.3 s | 24,528 |
| 21 | pdlp | 0/8 | - | 60.0 s | - |
| 22 | cpsat | 0/8 | - | 60.0 s | - |

---


## 問題

何種類もの原料を混ぜて 1 単位の製品を作るとき、各成分の含有量を決められた範囲に収めながら、原料費が最も安くなる配合の割合を決める問題です。原料ごとに多くの成分を含むため、制約行列が**密**な LP になります。内点法の正規方程式や、単体法の基底の分解の効率の差が出ます。(解説:[blending.md](../problems/blending.md))

![解の例](blending_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs | HiGHS | `mixture/highspy` | highs | 既定 | ✓最適 8 |
| highs-ipm | HiGHS | `mixture/highspy` | highs | solver=ipm | ✓最適 8 |
| wingopt-dense-inverse | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.factorization=dense_inverse | ✓最適 8 |
| glop | Google | `mixture/ortools` | glop | 既定 | ✓最適 8 |
| wingopt-noscale | wingopt | `mixture/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 8 |
| wingopt-mip | wingopt | `mixture/wingopt` | wingopt.mip | 既定 | ✓最適 8 |
| wingopt | wingopt | `mixture/wingopt` | wingopt.lp | 既定 | ✓最適 8 |
| wingopt-bound-flipping | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.dual_ratio=bound_flipping | ✓最適 8 |
| wingopt-recompute | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.reduced_costs=recompute | ✓最適 8 |
| scip | SCIP | `mixture/pyscipopt` | scip | 既定 | ✓最適 8 |
| wingopt-ipm | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 8 |
| wingopt-ipm-dense | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.linear_solver=dense | ✓最適 8 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `mixture/glpk` | glpk | 既定 | ✓最適 8 |
| wingopt-ipm-rows | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm, lp.ipm.upper_bounds=rows | ✓最適 8 |
| clp | COIN-OR | `mixture/ortools` | clp | 既定 | ✓最適 7 ✗検証で違反 1 |
| glpk-ipm | GLPK | `mixture/glpk` | glpk | method=interior | ✓最適 6 ✗エラー 2 |
| wingopt-largest-infeasibility | wingopt | `mixture/wingopt` | wingopt.lp | lp.simplex.dual_pricing=largest_infeasibility | ✓最適 6 ✗解なし(時間切れ) 2 |
| cbc | COIN-OR | `mixture/pulp` | cbc | 既定 | ✓最適 4 ✗検証で違反 4 |
| wingopt-primal | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 4 ✗解なし(時間切れ) 4 |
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
| highs | ✓ 0.012 s(2/2) | ✓ 0.223 s(2/2) | ✓ 1.308 s(2/2) | ✓ 3.466 s(2/2) |
| highs-ipm | ✓ 0.017 s(2/2) | ✓ 0.315 s(2/2) | ✓ 1.406 s(2/2) | ✓ 3.634 s(2/2) |
| wingopt-dense-inverse | ✓ 3.80 ms(2/2) | ✓ 0.176 s(2/2) | ✓ 1.884 s(2/2) | ✓ 5.300 s(2/2) |
| glop | ✓ 7.92 ms(2/2) | ✓ 0.279 s(2/2) | ✓ 2.447 s(2/2) | ✓ 7.793 s(2/2) |
| wingopt-noscale | ✓ 4.25 ms(2/2) | ✓ 0.195 s(2/2) | ✓ 2.066 s(2/2) | ✓ 9.699 s(2/2) |
| wingopt-mip | ✓ 4.20 ms(2/2) | ✓ 0.198 s(2/2) | ✓ 2.516 s(2/2) | ✓ 10.4 s(2/2) |
| wingopt | ✓ 4.43 ms(2/2) | ✓ 0.204 s(2/2) | ✓ 2.631 s(2/2) | ✓ 10.7 s(2/2) |
| wingopt-bound-flipping | ✓ 4.57 ms(2/2) | ✓ 0.229 s(2/2) | ✓ 2.703 s(2/2) | ✓ 10.9 s(2/2) |
| wingopt-recompute | ✓ 5.44 ms(2/2) | ✓ 0.299 s(2/2) | ✓ 3.343 s(2/2) | ✓ 13.2 s(2/2) |
| scip | ✓ 0.020 s(2/2) | ✓ 1.164 s(2/2) | ✓ 6.496 s(2/2) | ✓ 12.4 s(2/2) |
| wingopt-ipm | ✓ 8.57 ms(2/2) | ✓ 0.599 s(2/2) | ✓ 5.472 s(2/2) | ✓ 17.2 s(2/2) |
| wingopt-ipm-dense | ✓ 0.012 s(2/2) | ✓ 0.834 s(2/2) | ✓ 8.171 s(2/2) | ✓ 25.6 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x50 | 1000x200 | 2000x400 | 3000x600 |
| --- | ---: | ---: | ---: | ---: |
| glpk | ✓ 0.012 s(2/2) | ✓ 0.804 s(2/2) | ✓ 8.585 s(2/2) | ✓ 31.3 s(2/2) |
| wingopt-ipm-rows | ✓ 0.020 s(2/2) | ✓ 1.522 s(2/2) | ✓ 14.3 s(2/2) | ✓ 39.1 s(2/2) |
| clp | ✓ 4.22 ms(2/2) | ✓ 0.119 s(2/2) | ✓ 0.853 s(2/2) | △ 2.365 s(1/2) |
| glpk-ipm | ✓ 0.042 s(2/2) | ✓ 4.281 s(2/2) | ✓ 34.5 s(2/2) | ✗エラー |
| wingopt-largest-infeasibility | ✓ 8.08 ms(2/2) | ✓ 1.578 s(2/2) | ✓ 50.9 s(2/2) | ✗解なし(時間切れ) |
| cbc | ✓ 0.012 s(2/2) | ✓ 0.187 s(2/2) | ✗検証で違反 | ✗検証で違反 |
| wingopt-primal | ✓ 0.015 s(2/2) | ✓ 5.447 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| pdlp-tight | ✓ 0.107 s(2/2) | ✓ 17.1 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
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
| 実行した期間 | 2026-11-02T11:09:17+00:00 〜 2026-11-02T11:49:24+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 1674ef52e7e1273639fb60a53464be55312db940(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `437f7a25e70909c13bffacca0154814d553ed09d+dirty`・wingopt `1674ef52e7e1273639fb60a53464be55312db940(release)` |
