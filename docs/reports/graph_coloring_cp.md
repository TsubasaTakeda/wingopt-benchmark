---
marp: true
paginate: true
title: "graph_coloring_cp"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# graph_coloring_cp

グラフ彩色問題(色の数の最小化)で、wingopt の CP・局所探索と CP-SAT・MIP のソルバーを大きさごとに比べる

## 結論

- 最も良い方式は wingopt-cp-norestarts(解けた数 6/6、時間の幾何平均 0.019 s)。
- wingopt の wingopt-cp-norestarts が最も良い方式。
- 最も大きい v40 で最速は wingopt-cp-norestarts(0.616 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-cp-norestarts | 6/6 | 0.019 s | 0.207 s | 3,202,832 |
| 2 | cpsat-mip | 6/6 | 0.088 s | 0.313 s | - |
| 3 | wingopt-cp-middle | 6/6 | 0.038 s | 0.480 s | 7,310,633 |
| 4 | wingopt-cp-lns-random | 6/6 | 0.044 s | 0.579 s | 9,112,480 |
| 5 | wingopt-cp | 6/6 | 0.040 s | 0.580 s | 9,303,312 |
| 6 | wingopt-cp-nolns | 6/6 | 0.038 s | 0.596 s | 9,420,441 |
| 7 | wingopt-cp-geometric | 6/6 | 0.040 s | 0.655 s | 10,537,711 |
| 8 | cpsat | 6/6 | 0.220 s | 1.243 s | - |
| 9 | wingopt-cp-first-fail | 6/6 | 0.142 s | 1.441 s | 23,191,609 |
| 10 | wingopt-cp-hall | 6/6 | 0.104 s | 1.497 s | 9,303,312 |
| 11 | wingopt-cp-luby | 6/6 | 0.062 s | 1.646 s | 27,808,131 |
| 12 | wingopt-cp-linear | 6/6 | 0.203 s | 1.863 s | 29,525,487 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-mip-norins | 6/6 | 0.348 s | 2.343 s | 20,502 |
| 14 | wingopt-mip | 6/6 | 0.358 s | 2.972 s | 25,974 |
| 15 | highs | 6/6 | 1.223 s | 8.409 s | 193,339 |
| 16 | scip | 6/6 | 1.373 s | 8.804 s | 176,296 |
| 17 | wingopt-mip-cliquecuts | 5/6 | 0.210 s | 7.534 s | 21,393 |
| 18 | wingopt-cp-input-order | 4/6 | 0.311 s | 10.5 s | 16,987,879 |
| 19 | cbc | 4/6 | 0.743 s | 12.3 s | 13,993 |
| 20 | wingopt-mip-nosymmetry | 4/6 | 3.667 s | 17.6 s | 110,733 |
| 21 | glpk | 2/6 | 1.459 s | 28.7 s | 42,362 |
| 22 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 23 | wingopt-ls-noweighting | 0/6 | - | 60.0 s | - |
| 24 | wingopt-ls-linear | 0/6 | - | 60.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 26 | glop | 0/6 | - | 60.0 s | - |
| 27 | pdlp | 0/6 | - | 60.0 s | - |
| 28 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

グラフの頂点に色を塗り、辺で結ばれた 2 つの頂点は違う色にする問題です。使う色の数を最小にします。色の名前を入れ替えても同じ塗り方になる「対称性」が強く、MIP では限界が上がりにくく、CP では目的の上限の締め方と対称性の除去が効きます。(解説:[graph_coloring.md](../problems/graph_coloring.md))

![解の例](graph_coloring_cp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-norestarts | wingopt | `color/wingopt` | wingopt.cp | cp.restarts=False | ✓最適 6 |
| cpsat-mip | Google | `assignment/cpsat` | cpsat | 既定 | ✓最適 6 |
| wingopt-cp-middle | wingopt | `color/wingopt` | wingopt.cp | cp.value_selection=middle | ✓最適 6 |
| wingopt-cp-lns-random | wingopt | `color/wingopt` | wingopt.cp | cp.lns=random | ✓最適 6 |
| wingopt-cp | wingopt | `color/wingopt` | wingopt.cp | 既定 | ✓最適 6 |
| wingopt-cp-nolns | wingopt | `color/wingopt` | wingopt.cp | cp.lns=off | ✓最適 6 |
| wingopt-cp-geometric | wingopt | `color/wingopt` | wingopt.cp | cp.restart_interval=geometric | ✓最適 6 |
| cpsat | Google | `color/cpsat` | cpsat | 既定 | ✓最適 6 |
| wingopt-cp-first-fail | wingopt | `color/wingopt` | wingopt.cp | cp.variable_selection=first_fail | ✓最適 6 |
| wingopt-cp-hall | wingopt | `color/wingopt` | wingopt.cp | cp.all_different=hall_intervals | ✓最適 6 |
| wingopt-cp-luby | wingopt | `color/wingopt` | wingopt.cp | cp.restart_interval=luby | ✓最適 6 |
| wingopt-cp-linear | wingopt | `assignment/wingopt` | wingopt.cp | 既定 | ✓最適 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-mip-norins | wingopt | `assignment/wingopt` | wingopt.mip | mip.rins=False | ✓最適 6 |
| wingopt-mip | wingopt | `assignment/wingopt` | wingopt.mip | 既定 | ✓最適 6 |
| highs | HiGHS | `assignment/highspy` | highs | 既定 | ✓最適 6 |
| scip | SCIP | `assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| wingopt-mip-cliquecuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.clique_cuts=True | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-cp-input-order | wingopt | `color/wingopt` | wingopt.cp | cp.variable_selection=input_order | ✓最適 4 △実行可能(最適と未証明) 2 |
| cbc | COIN-OR | `assignment/pulp` | cbc | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-mip-nosymmetry | wingopt | `assignment/wingopt` | wingopt.mip | mip.symmetry=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| glpk | GLPK | `assignment/glpk` | glpk | 既定 | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-ls | wingopt | `color/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 6 |
| wingopt-ls-noweighting | wingopt | `color/wingopt` | wingopt.ls | ls.iterations=1000000000000, ls.weighting=False | △実行可能(最適と未証明) 6 |
| wingopt-ls-linear | wingopt | `assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-lp | wingopt | `assignment/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| glop | Google | `assignment/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `assignment/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `assignment/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](graph_coloring_cp/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](graph_coloring_cp/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](graph_coloring_cp/scaling.svg)

---

## 詳細:反復回数

![反復回数](graph_coloring_cp/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](graph_coloring_cp/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | v20 | v30 | v40 |
| --- | ---: | ---: | ---: |
| wingopt-cp-norestarts | ✓ 0.83 ms(2/2) | ✓ 0.013 s(2/2) | ✓ 0.603 s(2/2) |
| cpsat-mip | ✓ 0.015 s(2/2) | ✓ 0.049 s(2/2) | ✓ 0.899 s(2/2) |
| wingopt-cp-middle | ✓ 0.77 ms(2/2) | ✓ 0.049 s(2/2) | ✓ 1.436 s(2/2) |
| wingopt-cp-lns-random | ✓ 0.80 ms(2/2) | ✓ 0.059 s(2/2) | ✓ 1.759 s(2/2) |
| wingopt-cp | ✓ 0.93 ms(2/2) | ✓ 0.038 s(2/2) | ✓ 1.790 s(2/2) |
| wingopt-cp-nolns | ✓ 0.79 ms(2/2) | ✓ 0.038 s(2/2) | ✓ 1.814 s(2/2) |
| wingopt-cp-geometric | ✓ 0.90 ms(2/2) | ✓ 0.035 s(2/2) | ✓ 2.046 s(2/2) |
| cpsat | ✓ 0.012 s(2/2) | ✓ 0.242 s(2/2) | ✓ 3.754 s(2/2) |
| wingopt-cp-first-fail | ✓ 5.90 ms(2/2) | ✓ 0.104 s(2/2) | ✓ 4.643 s(2/2) |
| wingopt-cp-hall | ✓ 2.32 ms(2/2) | ✓ 0.097 s(2/2) | ✓ 5.018 s(2/2) |
| wingopt-cp-luby | ✓ 0.94 ms(2/2) | ✓ 0.047 s(2/2) | ✓ 5.421 s(2/2) |
| wingopt-cp-linear | ✓ 5.90 ms(2/2) | ✓ 0.227 s(2/2) | ✓ 6.223 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | v20 | v30 | v40 |
| --- | ---: | ---: | ---: |
| wingopt-mip-norins | ✓ 0.016 s(2/2) | ✓ 0.343 s(2/2) | ✓ 7.905 s(2/2) |
| wingopt-mip | ✓ 0.021 s(2/2) | ✓ 0.208 s(2/2) | ✓ 10.5 s(2/2) |
| highs | ✓ 0.023 s(2/2) | ✓ 1.882 s(2/2) | ✓ 42.0 s(2/2) |
| scip | ✓ 0.035 s(2/2) | ✓ 1.573 s(2/2) | ✓ 47.1 s(2/2) |
| wingopt-mip-cliquecuts | ✓ 0.010 s(2/2) | ✓ 0.375 s(2/2) | △ 28.0 s(1/2) |
| wingopt-cp-input-order | ✓ 0.077 s(2/2) | ✓ 1.265 s(2/2) | △実行可能(最適と未証明) |
| cbc | ✓ 0.099 s(2/2) | ✓ 5.570 s(2/2) | △実行可能(最適と未証明) |
| wingopt-mip-nosymmetry | ✓ 0.758 s(2/2) | ✓ 17.7 s(2/2) | △実行可能(最適と未証明) |
| glpk | ✓ 1.459 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-ls-noweighting | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-ls-linear | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | v20 | v30 | v40 |
| --- | ---: | ---: | ---: |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | graph_coloring |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | v20・v30・v40 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-10T17:59:27+00:00 〜 2026-11-10T18:42:08+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
