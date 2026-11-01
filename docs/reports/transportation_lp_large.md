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

- 最も良い方式は clp(解けた数 3/3、時間の幾何平均 2.581 s)。
- wingopt で最も良いのは wingopt-ipm(解けた数 3/3、シフト付きの時間で clp の 7.8 倍)。
- 最も大きい 1500x1500 で最速は clp(6.976 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:3/3 回(制約の違反 計 240 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | clp | 3/3 | 2.581 s | 3.999 s | 3,189 |
| 2 | highs | 3/3 | 3.929 s | 5.291 s | 3,004 |
| 3 | cbc | 3/3 | 5.627 s | 7.688 s | 2,892 |
| 4 | highs-ipm | 3/3 | 17.8 s | 23.1 s | 31 |
| 5 | wingopt-ipm | 3/3 | 23.2 s | 31.2 s | 28 |
| 6 | wingopt | 3/3 | 27.4 s | 34.3 s | 2,749 |
| 7 | wingopt-mip | 3/3 | 29.2 s | 38.2 s | 2,749 |
| 8 | glop | 3/3 | 29.7 s | 38.9 s | 8,223 |
| 9 | scip | 3/3 | 38.4 s | 44.1 s | 4,301 |
| 10 | pdlp-tight | 3/3 | 52.0 s | 56.0 s | 2,325 |
| 11 | glpk | 3/3 | 59.0 s | 70.9 s | 9,201 |
| 12 | glpk-ipm | 2/3 | 27.5 s | 74.5 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-primal | 1/3 | 44.1 s | 163.2 s | 50,486 |
| 14 | cpsat | 1/3 | 47.7 s | 167.0 s | - |
| 15 | pdlp | 0/3 | - | 300.0 s | - |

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
| highs | HiGHS | `route/highspy` | highs | 既定 | ✓最適 3 |
| cbc | COIN-OR | `route/pulp` | cbc | 既定 | ✓最適 3 |
| highs-ipm | HiGHS | `route/highspy` | highs | solver=ipm | ✓最適 3 |
| wingopt-ipm | wingopt | `route/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 3 |
| wingopt | wingopt | `route/wingopt` | wingopt.lp | 既定 | ✓最適 3 |
| wingopt-mip | wingopt | `route/wingopt` | wingopt.mip | 既定 | ✓最適 3 |
| glop | Google | `route/ortools` | glop | 既定 | ✓最適 3 |
| scip | SCIP | `route/pyscipopt` | scip | 既定 | ✓最適 3 |
| pdlp-tight | Google | `route/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✓最適 3 |
| glpk | GLPK | `route/glpk` | glpk | 既定 | ✓最適 3 |
| glpk-ipm | GLPK | `route/glpk` | glpk | method=interior | ✓最適 2 ✗時間超過 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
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
| clp | ✓ 0.451 s(1/1) | ✓ 5.463 s(1/1) | ✓ 6.976 s(1/1) |
| highs | ✓ 1.008 s(1/1) | ✓ 5.481 s(1/1) | ✓ 11.0 s(1/1) |
| cbc | ✓ 1.192 s(1/1) | ✓ 13.1 s(1/1) | ✓ 11.4 s(1/1) |
| highs-ipm | ✓ 3.110 s(1/1) | ✓ 38.4 s(1/1) | ✓ 47.2 s(1/1) |
| wingopt-ipm | ✓ 3.165 s(1/1) | ✓ 48.8 s(1/1) | ✓ 80.7 s(1/1) |
| wingopt | ✓ 4.823 s(1/1) | ✓ 36.9 s(1/1) | ✓ 115.0 s(1/1) |
| wingopt-mip | ✓ 4.037 s(1/1) | ✓ 55.2 s(1/1) | ✓ 112.0 s(1/1) |
| glop | ✓ 4.097 s(1/1) | ✓ 51.4 s(1/1) | ✓ 124.9 s(1/1) |
| scip | ✓ 8.114 s(1/1) | ✓ 90.6 s(1/1) | ✓ 77.1 s(1/1) |
| pdlp-tight | ✓ 15.7 s(1/1) | ✓ 56.9 s(1/1) | ✓ 157.6 s(1/1) |
| glpk | ✓ 8.013 s(1/1) | ✓ 91.5 s(1/1) | ✓ 279.4 s(1/1) |
| glpk-ipm | ✓ 7.441 s(1/1) | ✓ 101.5 s(1/1) | ✗時間超過 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 500x500 | 1000x1000 | 1500x1500 |
| --- | ---: | ---: | ---: |
| wingopt-primal | ✓ 44.1 s(1/1) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| cpsat | ✓ 47.7 s(1/1) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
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
| 実行した期間 | 2026-11-01T14:03:16+00:00 〜 2026-11-01T15:09:10+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 0740ce7acb49f93d9909669e4f2f795006c6608f+dirty(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `c2db3e2473549fe57876a737276f3b4f5bfce19e+dirty`・wingopt `0740ce7acb49f93d9909669e4f2f795006c6608f+dirty(release)` |
