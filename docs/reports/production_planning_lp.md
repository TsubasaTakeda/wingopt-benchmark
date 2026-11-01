---
marp: true
paginate: true
title: "production_planning_lp"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# production_planning_lp

多期間の生産計画(行の多い階段状の LP)で、全ソルバーの速さを大きさごとに比べる

## 結論

- 最も良い方式は glop(解けた数 8/8、時間の幾何平均 0.078 s)。
- wingopt で最も良いのは wingopt-ipm(解けた数 7/8、シフト付きの時間で glop の 96.2 倍)。
- 最も大きい 200x52 で最速は glop(0.321 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:8/8 回(制約の違反 計 3459 件・目的値の食い違い 計 0 件・エラー 0 回)
- pdlp-tight:7/8 回(制約の違反 計 177 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glop | 8/8 | 0.078 s | 0.137 s | 5,046 |
| 2 | highs | 8/8 | 0.089 s | 0.143 s | 8,984 |
| 3 | clp | 8/8 | 0.080 s | 0.144 s | 9,032 |
| 4 | cbc | 8/8 | 0.125 s | 0.206 s | 9,031 |
| 5 | highs-ipm | 8/8 | 0.359 s | 0.768 s | 25 |
| 6 | glpk-ipm | 8/8 | 0.299 s | 0.845 s | - |
| 7 | glpk | 8/8 | 0.349 s | 0.948 s | 5,556 |
| 8 | scip | 8/8 | 2.844 s | 7.950 s | 24,219 |
| 9 | wingopt-ipm | 7/8 | 4.311 s | 13.2 s | 22 |
| 10 | wingopt-primal | 2/8 | 0.478 s | 33.5 s | 2,638 |
| 11 | wingopt-noscale | 2/8 | 0.707 s | 33.8 s | 1,372 |
| 12 | wingopt | 2/8 | 1.547 s | 34.7 s | 2,684 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-mip | 2/8 | 2.095 s | 35.1 s | 2,684 |
| 14 | pdlp-tight | 1/8 | 3.407 s | 46.9 s | 115,520 |
| 15 | pdlp | 0/8 | - | 60.0 s | - |
| 16 | cpsat | 0/8 | - | 60.0 s | - |

---


## 問題

季節で揺れる需要に対して、製品ごと・期間ごとに作る量と持ち越す在庫を決め、生産費・在庫費・欠品費の合計を最小にする問題です。在庫の釣り合いの等式が期間をまたいでつながる(階段状の構造)LP で、係数は小数で大きさの桁が製品ごとに違います。行の数が多いので、単体法の 1 反復の重さの差が出ます。(解説:[production_planning.md](../problems/production_planning.md))

![解の例](production_planning_lp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glop | Google | `inventory/ortools` | glop | 既定 | ✓最適 8 |
| highs | HiGHS | `inventory/highspy` | highs | 既定 | ✓最適 8 |
| clp | COIN-OR | `inventory/ortools` | clp | 既定 | ✓最適 8 |
| cbc | COIN-OR | `inventory/pulp` | cbc | 既定 | ✓最適 8 |
| highs-ipm | HiGHS | `inventory/highspy` | highs | solver=ipm | ✓最適 8 |
| glpk-ipm | GLPK | `inventory/glpk` | glpk | method=interior | ✓最適 8 |
| glpk | GLPK | `inventory/glpk` | glpk | 既定 | ✓最適 8 |
| scip | SCIP | `inventory/pyscipopt` | scip | 既定 | ✓最適 8 |
| wingopt-ipm | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 7 ✗解なし(時間切れ) 1 |
| wingopt-primal | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✗解なし(時間切れ) 6 ✓最適 2 |
| wingopt-noscale | wingopt | `inventory/wingopt` | wingopt.lp | lp.scaling=off | ✗解なし(時間切れ) 6 ✓最適 2 |
| wingopt | wingopt | `inventory/wingopt` | wingopt.lp | 既定 | ✗解なし(時間切れ) 6 ✓最適 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-mip | wingopt | `inventory/wingopt` | wingopt.mip | 既定 | ✗解なし(時間切れ) 6 ✓最適 2 |
| pdlp-tight | Google | `inventory/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✗検証で違反 7 ✓最適 1 |
| pdlp | Google | `inventory/ortools` | pdlp | 既定 | ✗検証で違反 8 |
| cpsat | Google | `inventory/cpsat` | cpsat | 既定 | —非対応 8 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](production_planning_lp/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](production_planning_lp/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](production_planning_lp/scaling.svg)

---

## 詳細:反復回数

![反復回数](production_planning_lp/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x24 | 50x52 | 100x52 | 200x52 |
| --- | ---: | ---: | ---: | ---: |
| glop | ✓ 0.012 s(2/2) | ✓ 0.112 s(2/2) | ✓ 0.097 s(2/2) | ✓ 0.299 s(2/2) |
| highs | ✓ 0.016 s(2/2) | ✓ 0.080 s(2/2) | ✓ 0.147 s(2/2) | ✓ 0.330 s(2/2) |
| clp | ✓ 0.011 s(2/2) | ✓ 0.077 s(2/2) | ✓ 0.144 s(2/2) | ✓ 0.345 s(2/2) |
| cbc | ✓ 0.021 s(2/2) | ✓ 0.113 s(2/2) | ✓ 0.216 s(2/2) | ✓ 0.480 s(2/2) |
| highs-ipm | ✓ 0.042 s(2/2) | ✓ 0.272 s(2/2) | ✓ 0.664 s(2/2) | ✓ 2.223 s(2/2) |
| glpk-ipm | ✓ 0.014 s(2/2) | ✓ 0.254 s(2/2) | ✓ 0.998 s(2/2) | ✓ 2.225 s(2/2) |
| glpk | ✓ 0.018 s(2/2) | ✓ 0.287 s(2/2) | ✓ 1.141 s(2/2) | ✓ 2.495 s(2/2) |
| scip | ✓ 0.133 s(2/2) | ✓ 1.629 s(2/2) | ✓ 7.701 s(2/2) | ✓ 39.2 s(2/2) |
| wingopt-ipm | ✓ 0.242 s(2/2) | ✓ 5.411 s(2/2) | ✓ 16.8 s(2/2) | △ 56.9 s(1/2) |
| wingopt-primal | ✓ 0.478 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-noscale | ✓ 0.707 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt | ✓ 1.547 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x24 | 50x52 | 100x52 | 200x52 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-mip | ✓ 2.095 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| pdlp-tight | △ 3.407 s(1/2) | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |
| pdlp | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 | ✗検証で違反 |
| cpsat | —非対応 | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:正しさの食い違い
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- pdlp | 20x24 | seed 0:制約の違反 175 件、目的値の食い違い 0 件
- pdlp | 20x24 | seed 1:制約の違反 129 件、目的値の食い違い 0 件
- pdlp-tight | 20x24 | seed 1:制約の違反 6 件、目的値の食い違い 0 件
- pdlp | 50x52 | seed 0:制約の違反 351 件、目的値の食い違い 0 件
- pdlp-tight | 50x52 | seed 0:制約の違反 21 件、目的値の食い違い 0 件
- pdlp | 50x52 | seed 1:制約の違反 676 件、目的値の食い違い 0 件
- pdlp-tight | 50x52 | seed 1:制約の違反 23 件、目的値の食い違い 0 件
- pdlp | 100x52 | seed 0:制約の違反 521 件、目的値の食い違い 0 件
- pdlp-tight | 100x52 | seed 0:制約の違反 22 件、目的値の食い違い 0 件
- pdlp | 100x52 | seed 1:制約の違反 559 件、目的値の食い違い 0 件
- pdlp-tight | 100x52 | seed 1:制約の違反 34 件、目的値の食い違い 0 件
- pdlp | 200x52 | seed 0:制約の違反 61 件、目的値の食い違い 0 件
- pdlp-tight | 200x52 | seed 0:制約の違反 16 件、目的値の食い違い 0 件
- pdlp | 200x52 | seed 1:制約の違反 987 件、目的値の食い違い 0 件
- pdlp-tight | 200x52 | seed 1:制約の違反 55 件、目的値の食い違い 0 件

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | production_planning |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 20x24・50x52・100x52・200x52 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-01T15:52:39+00:00 〜 2026-11-01T17:23:46+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 306ae9b1c883a37142930bc059212c9b3054c0a7(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `5501190f951b515bd0e9c4e238403f3f99550a45+dirty`・wingopt `306ae9b1c883a37142930bc059212c9b3054c0a7(release)` |
