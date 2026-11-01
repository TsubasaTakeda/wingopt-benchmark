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

- 最も良い方式は glop(解けた数 8/8、時間の幾何平均 0.089 s)。
- wingopt で最も良いのは wingopt-ipm(解けた数 6/8、シフト付きの時間で glop の 83.8 倍)。
- 最も大きい 200x52 で最速は highs(0.357 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- pdlp:8/8 回(制約の違反 計 3459 件・目的値の食い違い 計 0 件・エラー 0 回)
- pdlp-tight:6/8 回(制約の違反 計 143 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glop | 8/8 | 0.089 s | 0.168 s | 5,046 |
| 2 | clp | 8/8 | 0.089 s | 0.173 s | 9,032 |
| 3 | highs | 8/8 | 0.102 s | 0.182 s | 8,984 |
| 4 | cbc | 8/8 | 0.133 s | 0.244 s | 9,031 |
| 5 | highs-ipm | 8/8 | 0.407 s | 0.951 s | 25 |
| 6 | glpk-ipm | 8/8 | 0.375 s | 1.222 s | - |
| 7 | glpk | 8/8 | 0.409 s | 1.403 s | 5,556 |
| 8 | scip | 8/8 | 3.297 s | 9.641 s | 24,219 |
| 9 | wingopt-ipm | 6/8 | 2.579 s | 14.1 s | 22 |
| 10 | wingopt-primal | 2/8 | 0.354 s | 33.4 s | 2,638 |
| 11 | wingopt-noscale | 2/8 | 0.613 s | 33.7 s | 1,372 |
| 12 | wingopt-mip | 2/8 | 1.289 s | 34.4 s | 2,684 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt | 2/8 | 1.304 s | 34.4 s | 2,684 |
| 14 | pdlp-tight | 1/8 | 3.422 s | 46.9 s | 115,520 |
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
| clp | COIN-OR | `inventory/ortools` | clp | 既定 | ✓最適 8 |
| highs | HiGHS | `inventory/highspy` | highs | 既定 | ✓最適 8 |
| cbc | COIN-OR | `inventory/pulp` | cbc | 既定 | ✓最適 8 |
| highs-ipm | HiGHS | `inventory/highspy` | highs | solver=ipm | ✓最適 8 |
| glpk-ipm | GLPK | `inventory/glpk` | glpk | method=interior | ✓最適 8 |
| glpk | GLPK | `inventory/glpk` | glpk | 既定 | ✓最適 8 |
| scip | SCIP | `inventory/pyscipopt` | scip | 既定 | ✓最適 8 |
| wingopt-ipm | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=ipm | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt-primal | wingopt | `inventory/wingopt` | wingopt.lp | lp.algorithm=simplex, lp.simplex.method=primal | ✗解なし(時間切れ) 6 ✓最適 2 |
| wingopt-noscale | wingopt | `inventory/wingopt` | wingopt.lp | lp.scaling=off | ✗解なし(時間切れ) 6 ✓最適 2 |
| wingopt-mip | wingopt | `inventory/wingopt` | wingopt.mip | 既定 | ✗解なし(時間切れ) 6 ✓最適 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt | wingopt | `inventory/wingopt` | wingopt.lp | 既定 | ✗解なし(時間切れ) 6 ✓最適 2 |
| pdlp-tight | Google | `inventory/ortools` | pdlp | termination_criteria.simple_optimality_criteria.eps_optimal_absolute=1e-08, termination_criteria.simple_optimality_criteria.eps_optimal_relative=1e-08 | ✗検証で違反 6 ✓最適 1 ✗解なし(時間切れ) 1 |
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
| glop | ✓ 0.010 s(2/2) | ✓ 0.104 s(2/2) | ✓ 0.182 s(2/2) | ✓ 0.330 s(2/2) |
| clp | ✓ 9.69 ms(2/2) | ✓ 0.073 s(2/2) | ✓ 0.243 s(2/2) | ✓ 0.361 s(2/2) |
| highs | ✓ 0.015 s(2/2) | ✓ 0.074 s(2/2) | ✓ 0.272 s(2/2) | ✓ 0.356 s(2/2) |
| cbc | ✓ 0.018 s(2/2) | ✓ 0.100 s(2/2) | ✓ 0.346 s(2/2) | ✓ 0.511 s(2/2) |
| highs-ipm | ✓ 0.042 s(2/2) | ✓ 0.224 s(2/2) | ✓ 1.132 s(2/2) | ✓ 2.564 s(2/2) |
| glpk-ipm | ✓ 0.015 s(2/2) | ✓ 0.224 s(2/2) | ✓ 2.010 s(2/2) | ✓ 2.872 s(2/2) |
| glpk | ✓ 0.016 s(2/2) | ✓ 0.242 s(2/2) | ✓ 2.304 s(2/2) | ✓ 3.046 s(2/2) |
| scip | ✓ 0.138 s(2/2) | ✓ 1.389 s(2/2) | ✓ 14.4 s(2/2) | ✓ 42.7 s(2/2) |
| wingopt-ipm | ✓ 0.165 s(2/2) | ✓ 4.654 s(2/2) | ✓ 22.4 s(2/2) | ✗解なし(時間切れ) |
| wingopt-primal | ✓ 0.354 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-noscale | ✓ 0.613 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-mip | ✓ 1.289 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x24 | 50x52 | 100x52 | 200x52 |
| --- | ---: | ---: | ---: | ---: |
| wingopt | ✓ 1.304 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| pdlp-tight | △ 3.422 s(1/2) | ✗検証で違反 | ✗解なし(時間切れ) ✗検証で違反 | ✗検証で違反 |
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
| 実行した期間 | 2026-11-01T12:34:27+00:00 〜 2026-11-01T13:15:54+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 0740ce7acb49f93d9909669e4f2f795006c6608f+dirty(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `c2db3e2473549fe57876a737276f3b4f5bfce19e+dirty`・wingopt `0740ce7acb49f93d9909669e4f2f795006c6608f+dirty(release)` |
