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
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# transportation_lp

輸送問題(LP)で、wingopt.lp の単体法・内点法と、他の全ソルバーの速さを大きさごとに比べる

## 結論

- 最も良い方式は clp(解けた数 12/12、時間の幾何平均 0.027 s)。
- wingopt で最も良いのは wingopt-ipm(解けた数 12/12、1.098 s、clp の 40.9 倍)。
- 最も大きい 300x300 で最速は clp(0.123 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:11/12 回(制約の違反 計 267 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約

| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | clp | 12/12 | 0.027 s | 0.052 s | 477 |
| 2 | highs | 12/12 | 0.061 s | 0.117 s | 480 |
| 3 | cbc | 12/12 | 0.100 s | 0.175 s | 456 |
| 4 | glop | 12/12 | 0.101 s | 0.304 s | 1,063 |
| 5 | highs-ipm | 12/12 | 0.168 s | 0.378 s | 19 |
| 6 | glpk | 12/12 | 0.127 s | 0.451 s | 1,071 |
| 7 | glpk-ipm | 12/12 | 0.132 s | 0.459 s | - |
| 8 | scip | 12/12 | 0.309 s | 0.845 s | 624 |
| 9 | cpsat | 12/12 | 1.369 s | 3.086 s | - |
| 10 | wingopt-ipm | 12/12 | 1.098 s | 3.237 s | 17 |
| 11 | wingopt-mip | 9/12 | 1.365 s | 11.5 s | 3,997 |
| 12 | wingopt-simplex | 9/12 | 1.615 s | 11.9 s | 3,997 |
| 13 | pdlp | 1/12 | 0.043 s | 49.5 s | 960 |

---

## 問題

複数の工場から複数の店へ、需要を満たしながら輸送費が最も安くなるように運ぶ量を決める問題です。変数がすべて連続の LP(線形計画問題)で、LP ソルバーの速さを比べるのに使います。(解説:[transportation.md](../problems/transportation.md))

![解の例](transportation_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー

| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| clp | COIN-OR | `route/ortools` | clp | 既定 | ✓最適 12 |
| highs | HiGHS | `route/highspy` | highs | 既定 | ✓最適 12 |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 12 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 12 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 12 |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 12 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 12 |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 12 |
| cpsat | Google | `route/cpsat` | cpsat | 既定 | ✓最適 12 |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 12 |
| wingopt-mip | wingopt | `route/wingopt` | wingopt.mip | 既定 | ✓最適 9 ✗解なし(時間切れ) 3 |
| wingopt-simplex | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=simplex | ✓最適 9 ✗解なし(時間切れ) 3 |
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

## 詳細:インスタンスごとの値

記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x50 | 100x100 | 200x200 | 300x300 |
| --- | ---: | ---: | ---: | ---: |
| clp | ✓ 3.95 ms(3/3) | ✓ 0.016 s(3/3) | ✓ 0.065 s(3/3) | ✓ 0.123 s(3/3) |
| highs | ✓ 0.010 s(3/3) | ✓ 0.035 s(3/3) | ✓ 0.140 s(3/3) | ✓ 0.278 s(3/3) |
| cbc | ✓ 0.016 s(3/3) | ✓ 0.071 s(3/3) | ✓ 0.233 s(3/3) | ✓ 0.377 s(3/3) |
| glop | ✓ 9.39 ms(3/3) | ✓ 0.041 s(3/3) | ✓ 0.313 s(3/3) | ✓ 0.870 s(3/3) |
| highs-ipm | ✓ 0.026 s(3/3) | ✓ 0.089 s(3/3) | ✓ 0.334 s(3/3) | ✓ 1.020 s(3/3) |
| glpk | ✓ 8.61 ms(3/3) | ✓ 0.055 s(3/3) | ✓ 0.380 s(3/3) | ✓ 1.418 s(3/3) |
| glpk-ipm | ✓ 8.62 ms(3/3) | ✓ 0.059 s(3/3) | ✓ 0.424 s(3/3) | ✓ 1.400 s(3/3) |
| scip | ✓ 0.029 s(3/3) | ✓ 0.183 s(3/3) | ✓ 0.737 s(3/3) | ✓ 2.356 s(3/3) |
| cpsat | ✓ 0.168 s(3/3) | ✓ 0.602 s(3/3) | ✓ 3.636 s(3/3) | ✓ 9.580 s(3/3) |
| wingopt-ipm | ✓ 0.066 s(3/3) | ✓ 0.581 s(3/3) | ✓ 3.393 s(3/3) | ✓ 11.2 s(3/3) |
| wingopt-mip | ✓ 0.104 s(3/3) | ✓ 1.506 s(3/3) | ✓ 16.2 s(3/3) | ✗解なし(時間切れ) |
| wingopt-simplex | ✓ 0.129 s(3/3) | ✓ 1.906 s(3/3) | ✓ 17.2 s(3/3) | ✗解なし(時間切れ) |
| pdlp | △ 0.043 s(1/3) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |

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
| 実行した期間 | 2026-11-01T03:05:42+00:00 〜 2026-11-01T06:49:57+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・wingopt 0.0.0 |
| commit | wingopt-bench `40f60dba473d4f88cc6e5e464bd6c6b39d693551+dirty`・wingopt `412e257ffc0974c98cea03fbd1895d2b50509baa+dirty` |
