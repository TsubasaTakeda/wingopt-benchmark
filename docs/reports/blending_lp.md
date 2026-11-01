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

- 最も良い方式は highs(解けた数 8/8、時間の幾何平均 0.313 s)。
- wingopt で最も良いのは wingopt-noscale(解けた数 8/8、シフト付きの時間で highs の 7.3 倍)。
- 最も大きい 3000x600 で最速は clp(2.327 s)。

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
| 1 | highs | 8/8 | 0.313 s | 1.148 s | 941 |
| 2 | highs-ipm | 8/8 | 0.398 s | 1.240 s | 18 |
| 3 | glop | 8/8 | 0.423 s | 2.241 s | 2,013 |
| 4 | scip | 8/8 | 1.112 s | 4.132 s | 5,386 |
| 5 | glpk | 8/8 | 1.211 s | 6.870 s | 2,689 |
| 6 | wingopt-noscale | 8/8 | 1.274 s | 8.421 s | 3,804 |
| 7 | clp | 7/8 | 0.118 s | 3.366 s | 645 |
| 8 | wingopt-mip | 6/8 | 0.598 s | 12.3 s | 4,320 |
| 9 | wingopt | 6/8 | 0.617 s | 12.5 s | 4,320 |
| 10 | wingopt-primal | 6/8 | 0.680 s | 13.2 s | 15,822 |
| 11 | glpk-ipm | 6/8 | 1.756 s | 15.6 s | - |
| 12 | cbc | 4/8 | 0.046 s | 16.6 s | 298 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-ipm | 4/8 | 0.770 s | 20.8 s | 16 |
| 14 | pdlp-tight | 4/8 | 1.305 s | 24.2 s | 24,528 |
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
| wingopt-noscale | wingopt | `mixture/wingopt` | wingopt.lp | lp.scaling=off | ✓最適 8 |
| clp | COIN-OR | `mixture/ortools` | clp | 既定 | ✓最適 7 ✗検証で違反 1 |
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
| highs | ✓ 0.011 s(2/2) | ✓ 0.208 s(2/2) | ✓ 1.255 s(2/2) | ✓ 3.421 s(2/2) |
| highs-ipm | ✓ 0.017 s(2/2) | ✓ 0.295 s(2/2) | ✓ 1.371 s(2/2) | ✓ 3.608 s(2/2) |
| glop | ✓ 7.11 ms(2/2) | ✓ 0.272 s(2/2) | ✓ 2.026 s(2/2) | ✓ 8.163 s(2/2) |
| scip | ✓ 0.018 s(2/2) | ✓ 1.182 s(2/2) | ✓ 5.959 s(2/2) | ✓ 12.3 s(2/2) |
| glpk | ✓ 0.012 s(2/2) | ✓ 0.716 s(2/2) | ✓ 8.316 s(2/2) | ✓ 31.2 s(2/2) |
| wingopt-noscale | ✓ 6.52 ms(2/2) | ✓ 0.948 s(2/2) | ✓ 10.2 s(2/2) | ✓ 42.0 s(2/2) |
| clp | ✓ 4.39 ms(2/2) | ✓ 0.116 s(2/2) | ✓ 0.734 s(2/2) | △ 2.327 s(1/2) |
| wingopt-mip | ✓ 8.01 ms(2/2) | ✓ 1.230 s(2/2) | ✓ 21.7 s(2/2) | ✗解なし(時間切れ) |
| wingopt | ✓ 8.77 ms(2/2) | ✓ 1.195 s(2/2) | ✓ 22.4 s(2/2) | ✗解なし(時間切れ) |
| wingopt-primal | ✓ 7.99 ms(2/2) | ✓ 1.546 s(2/2) | ✓ 25.5 s(2/2) | ✗解なし(時間切れ) |
| glpk-ipm | ✓ 0.040 s(2/2) | ✓ 4.048 s(2/2) | ✓ 33.8 s(2/2) | ✗エラー |
| cbc | ✓ 0.011 s(2/2) | ✓ 0.188 s(2/2) | ✗検証で違反 | ✗検証で違反 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x50 | 1000x200 | 2000x400 | 3000x600 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-ipm | ✓ 0.073 s(2/2) | ✓ 8.169 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| pdlp-tight | ✓ 0.101 s(2/2) | ✓ 16.8 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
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
| 実行した期間 | 2026-11-01T16:20:58+00:00 〜 2026-11-01T17:42:57+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 306ae9b1c883a37142930bc059212c9b3054c0a7(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `5501190f951b515bd0e9c4e238403f3f99550a45+dirty`・wingopt `306ae9b1c883a37142930bc059212c9b3054c0a7(release)` |
