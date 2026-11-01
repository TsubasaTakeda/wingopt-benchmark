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

- 最も良い方式は highs(解けた数 8/8、時間の幾何平均 0.565 s)。
- wingopt で最も良いのは wingopt-noscale(解けた数 6/8、シフト付きの時間で highs の 6.8 倍)。
- 最も大きい 3000x600 で最速は highs(5.283 s)。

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
| 1 | highs | 8/8 | 0.565 s | 1.754 s | 941 |
| 2 | highs-ipm | 8/8 | 0.672 s | 1.829 s | 18 |
| 3 | glop | 8/8 | 0.820 s | 3.666 s | 2,013 |
| 4 | scip | 8/8 | 1.789 s | 5.871 s | 5,386 |
| 5 | glpk | 8/8 | 2.110 s | 9.366 s | 2,689 |
| 6 | clp | 7/8 | 0.256 s | 4.093 s | 645 |
| 7 | wingopt-noscale | 6/8 | 0.670 s | 11.9 s | 2,312 |
| 8 | wingopt-mip | 6/8 | 1.016 s | 14.5 s | 4,320 |
| 9 | wingopt | 6/8 | 1.065 s | 15.7 s | 4,320 |
| 10 | wingopt-primal | 6/8 | 1.077 s | 16.0 s | 15,822 |
| 11 | glpk-ipm | 6/8 | 2.929 s | 19.5 s | - |
| 12 | cbc | 4/8 | 0.099 s | 16.8 s | 298 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm | 4/8 | 1.210 s | 23.7 s | 16 |
| 14 | pdlp-tight | 3/8 | 0.951 s | 29.8 s | 10,325 |
| 15 | pdlp | 0/8 | - | 60.0 s | - |
| 16 | cpsat | 0/8 | - | 60.0 s | - |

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
| glop | Google | `mixture/ortools` | glop | 既定 | ✓最適 8 |
| scip | SCIP | `mixture/pyscipopt` | scip | 既定 | ✓最適 8 |
| glpk | GLPK | `mixture/glpk` | glpk | 既定 | ✓最適 8 |
| clp | COIN-OR | `mixture/ortools` | clp | 既定 | ✓最適 7 ✗検証で違反 1 |
| wingopt-noscale | wingopt | `mixture/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt-mip | wingopt | `mixture/wingopt` | wingopt.mip | 既定 | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt | wingopt | `mixture/wingopt` | wingopt.lp | 既定 | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt-primal | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✓最適 6 ✗解なし(時間切れ) 2 |
| glpk-ipm | GLPK | `mixture/glpk` | glpk | method=interior | ✓最適 6 ✗エラー 2 |
| cbc | COIN-OR | `mixture/pulp` | cbc | 既定 | ✓最適 4 ✗検証で違反 4 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-ipm | wingopt | `mixture/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 4 ✗解なし(時間切れ) 4 |
| pdlp-tight | Google | `mixture/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✗解なし(時間切れ) 5 ✓最適 3 |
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
| highs | ✓ 0.019 s(2/2) | ✓ 0.566 s(2/2) | ✓ 1.799 s(2/2) | ✓ 5.272 s(2/2) |
| highs-ipm | ✓ 0.031 s(2/2) | ✓ 0.641 s(2/2) | ✓ 1.927 s(2/2) | ✓ 5.372 s(2/2) |
| glop | ✓ 0.014 s(2/2) | ✓ 0.718 s(2/2) | ✓ 2.956 s(2/2) | ✓ 14.9 s(2/2) |
| scip | ✓ 0.028 s(2/2) | ✓ 2.431 s(2/2) | ✓ 8.429 s(2/2) | ✓ 17.6 s(2/2) |
| glpk | ✓ 0.020 s(2/2) | ✓ 1.857 s(2/2) | ✓ 12.3 s(2/2) | ✓ 42.7 s(2/2) |
| clp | ✓ 9.84 ms(2/2) | ✓ 0.317 s(2/2) | ✓ 1.015 s(2/2) | △ 7.178 s(1/2) |
| wingopt-noscale | ✓ 8.88 ms(2/2) | ✓ 1.927 s(2/2) | ✓ 17.5 s(2/2) | ✗解なし(時間切れ) |
| wingopt-mip | ✓ 0.014 s(2/2) | ✓ 2.474 s(2/2) | ✓ 30.6 s(2/2) | ✗解なし(時間切れ) |
| wingopt | ✓ 0.012 s(2/2) | ✓ 2.568 s(2/2) | ✓ 39.0 s(2/2) | ✗解なし(時間切れ) |
| wingopt-primal | ✓ 0.011 s(2/2) | ✓ 2.758 s(2/2) | ✓ 40.7 s(2/2) | ✗解なし(時間切れ) |
| glpk-ipm | ✓ 0.058 s(2/2) | ✓ 9.637 s(2/2) | ✓ 44.9 s(2/2) | ✗エラー |
| cbc | ✓ 0.018 s(2/2) | ✓ 0.536 s(2/2) | ✗検証で違反 | ✗検証で違反 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x50 | 1000x200 | 2000x400 | 3000x600 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-ipm | ✓ 0.093 s(2/2) | ✓ 15.8 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| pdlp-tight | ✓ 0.182 s(2/2) | △ 26.0 s(1/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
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
| 実行した期間 | 2026-11-01T13:16:05+00:00 〜 2026-11-01T14:03:07+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 0740ce7acb49f93d9909669e4f2f795006c6608f+dirty(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `c2db3e2473549fe57876a737276f3b4f5bfce19e+dirty`・wingopt `0740ce7acb49f93d9909669e4f2f795006c6608f+dirty(release)` |
