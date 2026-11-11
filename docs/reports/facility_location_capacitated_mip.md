---
marp: true
paginate: true
title: "facility_location_capacitated_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# facility_location_capacitated_mip

容量のきつい施設配置問題(0-1 と連続の MIP。容量の合計は需要の 1.5 倍)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は glpk(解けた数 6/6、時間の幾何平均 2.015 s)。
- wingopt で最も良いのは wingopt-first(解けた数 6/6、シフト付きの時間で glpk の 1.7 倍)。
- 最も大きい 80x200 で最速は glpk(18.8 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glpk | 6/6 | 2.015 s | 5.867 s | 11,803 |
| 2 | cbc | 6/6 | 3.352 s | 7.435 s | 11,797 |
| 3 | highs | 6/6 | 5.188 s | 9.376 s | 10,934 |
| 4 | scip | 6/6 | 6.727 s | 9.493 s | 18,937 |
| 5 | wingopt-first | 6/6 | 4.016 s | 10.1 s | 54,146 |
| 6 | wingopt-nomircuts | 6/6 | 4.205 s | 10.5 s | 55,069 |
| 7 | wingopt-norins | 6/6 | 4.205 s | 10.6 s | 42,541 |
| 8 | wingopt-nopropagation | 6/6 | 4.844 s | 11.5 s | 48,103 |
| 9 | wingopt | 6/6 | 5.688 s | 12.5 s | 62,152 |
| 10 | wingopt-covercuts-nolifting | 6/6 | 5.434 s | 12.6 s | 62,152 |
| 11 | wingopt-mircuts | 6/6 | 5.684 s | 12.6 s | 62,152 |
| 12 | wingopt-nointegrality | 6/6 | 5.484 s | 12.6 s | 62,152 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-norounding | 6/6 | 5.730 s | 12.7 s | 62,152 |
| 14 | wingopt-covercuts | 6/6 | 5.455 s | 12.7 s | 62,152 |
| 15 | wingopt-nosymmetry | 6/6 | 5.489 s | 12.7 s | 62,152 |
| 16 | wingopt-nofixpropagate | 6/6 | 5.567 s | 12.9 s | 51,205 |
| 17 | wingopt-pseudocost | 5/6 | 2.204 s | 10.6 s | 33,357 |
| 18 | wingopt-most-fractional | 5/6 | 2.260 s | 10.8 s | 32,278 |
| 19 | wingopt-nodivebacktracking | 5/6 | 3.463 s | 12.7 s | 42,784 |
| 20 | wingopt-noexactlyone | 5/6 | 3.473 s | 12.8 s | 42,830 |
| 21 | wingopt-nolockrounding | 5/6 | 3.528 s | 12.9 s | 42,830 |
| 22 | wingopt-nooneopt | 5/6 | 3.377 s | 12.9 s | 42,830 |
| 23 | wingopt-nofixresolve | 5/6 | 3.417 s | 13.0 s | 42,023 |
| 24 | cpsat | 5/6 | 6.509 s | 14.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-depth-first | 5/6 | 4.628 s | 14.1 s | 48,067 |
| 26 | wingopt-nowarm | 2/6 | 1.676 s | 28.8 s | 46,613 |
| 27 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 28 | wingopt-cp | 0/6 | - | 60.0 s | - |
| 29 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 30 | glop | 0/6 | - | 60.0 s | - |
| 31 | pdlp | 0/6 | - | 60.0 s | - |
| 32 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

どの倉庫(施設)を開き、各顧客へどの倉庫からどれだけ運ぶかを決めて、開設費と輸送費の合計を最小にする問題です。0-1 変数(開くか)と連続変数(輸送量)の両方を持つ MIP で、LP 緩和の強さ(定式化の良し悪し)がソルバーの速さに大きく効きます。(解説:[facility_location.md](../problems/facility_location.md))

![解の例](facility_location_capacitated_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `flow/glpk` | glpk | 既定 | ✓最適 6 |
| cbc | COIN-OR | `flow/pulp` | cbc | 既定 | ✓最適 6 |
| highs | HiGHS | `flow/highspy` | highs | 既定 | ✓最適 6 |
| scip | SCIP | `flow/pyscipopt` | scip | 既定 | ✓最適 6 |
| wingopt-first | wingopt | `flow/wingopt` | wingopt.mip | mip.branching=first | ✓最適 6 |
| wingopt-nomircuts | wingopt | `flow/wingopt` | wingopt.mip | mip.mir_cuts=off | ✓最適 6 |
| wingopt-norins | wingopt | `flow/wingopt` | wingopt.mip | mip.rins=False | ✓最適 6 |
| wingopt-nopropagation | wingopt | `flow/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 6 |
| wingopt | wingopt | `flow/wingopt` | wingopt.mip | 既定 | ✓最適 6 |
| wingopt-covercuts-nolifting | wingopt | `flow/wingopt` | wingopt.mip | mip.cover_cuts=True, mip.cover_lifting=False | ✓最適 6 |
| wingopt-mircuts | wingopt | `flow/wingopt` | wingopt.mip | mip.mir_cuts=on | ✓最適 6 |
| wingopt-nointegrality | wingopt | `flow/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-norounding | wingopt | `flow/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 6 |
| wingopt-covercuts | wingopt | `flow/wingopt` | wingopt.mip | mip.cover_cuts=True | ✓最適 6 |
| wingopt-nosymmetry | wingopt | `flow/wingopt` | wingopt.mip | mip.symmetry=False | ✓最適 6 |
| wingopt-nofixpropagate | wingopt | `flow/wingopt` | wingopt.mip | mip.fix_propagate=False | ✓最適 6 |
| wingopt-pseudocost | wingopt | `flow/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-most-fractional | wingopt | `flow/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nodivebacktracking | wingopt | `flow/wingopt` | wingopt.mip | mip.dive_backtracking=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-noexactlyone | wingopt | `flow/wingopt` | wingopt.mip | mip.exactly_one=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nolockrounding | wingopt | `flow/wingopt` | wingopt.mip | mip.lock_rounding=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nooneopt | wingopt | `flow/wingopt` | wingopt.mip | mip.one_opt=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nofixresolve | wingopt | `flow/wingopt` | wingopt.mip | mip.fix_and_resolve=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| cpsat | Google | `flow/cpsat` | cpsat | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-depth-first | wingopt | `flow/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nowarm | wingopt | `flow/wingopt` | wingopt.mip | mip.warm_start=False | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-lp | wingopt | `flow/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| wingopt-cp | wingopt | `flow/wingopt` | wingopt.cp | 既定 | —非対応 6 |
| wingopt-ls | wingopt | `flow/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 6 |
| glop | Google | `flow/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `flow/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `flow/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](facility_location_capacitated_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](facility_location_capacitated_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](facility_location_capacitated_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](facility_location_capacitated_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](facility_location_capacitated_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x60 | 50x150 | 80x200 |
| --- | ---: | ---: | ---: |
| glpk | ✓ 0.131 s(2/2) | ✓ 3.889 s(2/2) | ✓ 16.0 s(2/2) |
| cbc | ✓ 0.327 s(2/2) | ✓ 4.755 s(2/2) | ✓ 24.2 s(2/2) |
| highs | ✓ 0.623 s(2/2) | ✓ 8.492 s(2/2) | ✓ 26.4 s(2/2) |
| scip | ✓ 1.463 s(2/2) | ✓ 8.605 s(2/2) | ✓ 24.2 s(2/2) |
| wingopt-first | ✓ 0.255 s(2/2) | ✓ 6.931 s(2/2) | ✓ 36.6 s(2/2) |
| wingopt-nomircuts | ✓ 0.282 s(2/2) | ✓ 6.849 s(2/2) | ✓ 38.5 s(2/2) |
| wingopt-norins | ✓ 0.290 s(2/2) | ✓ 6.255 s(2/2) | ✓ 41.0 s(2/2) |
| wingopt-nopropagation | ✓ 0.323 s(2/2) | ✓ 8.623 s(2/2) | ✓ 40.8 s(2/2) |
| wingopt | ✓ 0.427 s(2/2) | ✓ 9.363 s(2/2) | ✓ 46.0 s(2/2) |
| wingopt-covercuts-nolifting | ✓ 0.366 s(2/2) | ✓ 9.414 s(2/2) | ✓ 46.5 s(2/2) |
| wingopt-mircuts | ✓ 0.416 s(2/2) | ✓ 9.504 s(2/2) | ✓ 46.5 s(2/2) |
| wingopt-nointegrality | ✓ 0.368 s(2/2) | ✓ 9.765 s(2/2) | ✓ 45.9 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x60 | 50x150 | 80x200 |
| --- | ---: | ---: | ---: |
| wingopt-norounding | ✓ 0.426 s(2/2) | ✓ 9.680 s(2/2) | ✓ 45.6 s(2/2) |
| wingopt-covercuts | ✓ 0.366 s(2/2) | ✓ 9.351 s(2/2) | ✓ 47.5 s(2/2) |
| wingopt-nosymmetry | ✓ 0.373 s(2/2) | ✓ 9.276 s(2/2) | ✓ 47.8 s(2/2) |
| wingopt-nofixpropagate | ✓ 0.353 s(2/2) | ✓ 11.1 s(2/2) | ✓ 43.9 s(2/2) |
| wingopt-pseudocost | ✓ 0.212 s(2/2) | ✓ 6.458 s(2/2) | △ 27.8 s(1/2) |
| wingopt-most-fractional | ✓ 0.209 s(2/2) | ✓ 6.910 s(2/2) | △ 28.1 s(1/2) |
| wingopt-nodivebacktracking | ✓ 0.391 s(2/2) | ✓ 9.137 s(2/2) | △ 38.9 s(1/2) |
| wingopt-noexactlyone | ✓ 0.387 s(2/2) | ✓ 9.296 s(2/2) | △ 39.0 s(1/2) |
| wingopt-nolockrounding | ✓ 0.395 s(2/2) | ✓ 9.398 s(2/2) | △ 39.7 s(1/2) |
| wingopt-nooneopt | ✓ 0.352 s(2/2) | ✓ 9.244 s(2/2) | △ 41.4 s(1/2) |
| wingopt-nofixresolve | ✓ 0.358 s(2/2) | ✓ 9.316 s(2/2) | △ 41.8 s(1/2) |
| cpsat | ✓ 1.774 s(2/2) | ✓ 9.863 s(2/2) | △ 38.2 s(1/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x60 | 50x150 | 80x200 |
| --- | ---: | ---: | ---: |
| wingopt-depth-first | ✓ 0.605 s(2/2) | ✓ 12.0 s(2/2) | △ 40.6 s(1/2) |
| wingopt-nowarm | ✓ 1.676 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| wingopt-cp | —非対応 | —非対応 | —非対応 |
| wingopt-ls | —非対応 | —非対応 | —非対応 |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | facility_location |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 20x60・50x150・80x200 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T01:49:08+00:00 〜 2026-11-11T02:45:17+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
