---
marp: true
paginate: true
title: "lot_sizing_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# lot_sizing_mip

ロットサイジング(0-1 と連続の MIP)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は wingopt-pseudocost(解けた数 6/6、時間の幾何平均 0.122 s)。
- wingopt の wingopt-pseudocost が最も良い方式。
- 最も大きい 10x20 で最速は wingopt-pseudocost(0.498 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- cbc:1/6 回(制約の違反 計 90 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-pseudocost | 6/6 | 0.122 s | 0.243 s | 5,467 |
| 2 | wingopt-norins | 6/6 | 0.146 s | 0.290 s | 4,110 |
| 3 | wingopt-nooneopt | 6/6 | 0.181 s | 0.347 s | 6,145 |
| 4 | wingopt-covercuts-nolifting | 6/6 | 0.187 s | 0.348 s | 6,145 |
| 5 | wingopt-nofixpropagate | 6/6 | 0.179 s | 0.348 s | 5,906 |
| 6 | wingopt-nointegrality | 6/6 | 0.183 s | 0.349 s | 6,145 |
| 7 | wingopt-covercuts | 6/6 | 0.189 s | 0.353 s | 6,145 |
| 8 | wingopt-nosymmetry | 6/6 | 0.186 s | 0.354 s | 6,145 |
| 9 | wingopt-nolockrounding | 6/6 | 0.189 s | 0.356 s | 6,145 |
| 10 | wingopt-nofixresolve | 6/6 | 0.191 s | 0.356 s | 5,327 |
| 11 | wingopt-nodivebacktracking | 6/6 | 0.194 s | 0.358 s | 6,152 |
| 12 | wingopt-norounding | 6/6 | 0.187 s | 0.366 s | 6,145 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-nomircuts | 6/6 | 0.191 s | 0.368 s | 6,145 |
| 14 | wingopt-noexactlyone | 6/6 | 0.197 s | 0.377 s | 6,145 |
| 15 | wingopt-most-fractional | 6/6 | 0.143 s | 0.379 s | 7,108 |
| 16 | wingopt-nopropagation | 6/6 | 0.222 s | 0.391 s | 6,590 |
| 17 | wingopt | 6/6 | 0.205 s | 0.397 s | 6,145 |
| 18 | wingopt-big-m | 6/6 | 0.222 s | 0.400 s | 6,783 |
| 19 | wingopt-depth-first | 6/6 | 0.231 s | 0.456 s | 8,232 |
| 20 | wingopt-first | 6/6 | 0.174 s | 0.501 s | 8,883 |
| 21 | scip | 6/6 | 0.458 s | 0.783 s | 2,030 |
| 22 | cpsat | 6/6 | 0.477 s | 0.892 s | - |
| 23 | highs | 6/6 | 0.458 s | 1.001 s | 3,522 |
| 24 | highs-big-m | 6/6 | 0.445 s | 1.013 s | 3,663 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-mircuts | 6/6 | 0.656 s | 1.934 s | 23,956 |
| 26 | wingopt-nowarm | 6/6 | 1.011 s | 2.247 s | 174,949 |
| 27 | cbc | 5/6 | 0.448 s | 4.566 s | 2,763 |
| 28 | wingopt-nopathcuts | 4/6 | 0.153 s | 9.514 s | 8,264 |
| 29 | glpk | 2/6 | 0.194 s | 26.9 s | 4,346 |
| 30 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 31 | wingopt-cp | 0/6 | - | 60.0 s | - |
| 32 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 33 | glop | 0/6 | - | 60.0 s | - |
| 34 | pdlp | 0/6 | - | 60.0 s | - |
| 35 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

複数の製品を、期間ごとの需要に間に合うよう、どの期間にどれだけ作るかを決める問題です。製品を作る期間には段取り(機械の切り替え)の費用と時間がかかり、作り溜めると在庫の費用がかかります。段取りの 0-1 変数と、生産量・在庫の連続変数を「大きな M」でつなぐため、M の強さと切除平面(MIR など)の効き方を比べます。(解説:[lot_sizing.md](../problems/lot_sizing.md))

![解の例](lot_sizing_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-pseudocost | wingopt | `setup/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 6 |
| wingopt-norins | wingopt | `setup/wingopt` | wingopt.mip | mip.rins=False | ✓最適 6 |
| wingopt-nooneopt | wingopt | `setup/wingopt` | wingopt.mip | mip.one_opt=False | ✓最適 6 |
| wingopt-covercuts-nolifting | wingopt | `setup/wingopt` | wingopt.mip | mip.cover_cuts=True, mip.cover_lifting=False | ✓最適 6 |
| wingopt-nofixpropagate | wingopt | `setup/wingopt` | wingopt.mip | mip.fix_propagate=False | ✓最適 6 |
| wingopt-nointegrality | wingopt | `setup/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 6 |
| wingopt-covercuts | wingopt | `setup/wingopt` | wingopt.mip | mip.cover_cuts=True | ✓最適 6 |
| wingopt-nosymmetry | wingopt | `setup/wingopt` | wingopt.mip | mip.symmetry=False | ✓最適 6 |
| wingopt-nolockrounding | wingopt | `setup/wingopt` | wingopt.mip | mip.lock_rounding=False | ✓最適 6 |
| wingopt-nofixresolve | wingopt | `setup/wingopt` | wingopt.mip | mip.fix_and_resolve=False | ✓最適 6 |
| wingopt-nodivebacktracking | wingopt | `setup/wingopt` | wingopt.mip | mip.dive_backtracking=False | ✓最適 6 |
| wingopt-norounding | wingopt | `setup/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-nomircuts | wingopt | `setup/wingopt` | wingopt.mip | mip.mir_cuts=off | ✓最適 6 |
| wingopt-noexactlyone | wingopt | `setup/wingopt` | wingopt.mip | mip.exactly_one=False | ✓最適 6 |
| wingopt-most-fractional | wingopt | `setup/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 6 |
| wingopt-nopropagation | wingopt | `setup/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 6 |
| wingopt | wingopt | `setup/wingopt` | wingopt.mip | 既定 | ✓最適 6 |
| wingopt-big-m | wingopt | `setup/wingopt` | wingopt.mip | 制約=balance+capacity+setup_big_m | ✓最適 6 |
| wingopt-depth-first | wingopt | `setup/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 6 |
| wingopt-first | wingopt | `setup/wingopt` | wingopt.mip | mip.branching=first | ✓最適 6 |
| scip | SCIP | `setup/pyscipopt` | scip | 既定 | ✓最適 6 |
| cpsat | Google | `setup/cpsat` | cpsat | 既定 | ✓最適 6 |
| highs | HiGHS | `setup/highspy` | highs | 既定 | ✓最適 6 |
| highs-big-m | HiGHS | `setup/highspy` | highs | 制約=balance+capacity+setup_big_m | ✓最適 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-mircuts | wingopt | `setup/wingopt` | wingopt.mip | mip.mir_cuts=on | ✓最適 6 |
| wingopt-nowarm | wingopt | `setup/wingopt` | wingopt.mip | mip.warm_start=False | ✓最適 6 |
| cbc | COIN-OR | `setup/pulp` | cbc | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nopathcuts | wingopt | `setup/wingopt` | wingopt.mip | mip.path_cuts=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| glpk | GLPK | `setup/glpk` | glpk | 既定 | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-lp | wingopt | `setup/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| wingopt-cp | wingopt | `setup/wingopt` | wingopt.cp | 既定 | —非対応 6 |
| wingopt-ls | wingopt | `setup/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 6 |
| glop | Google | `setup/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `setup/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `setup/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](lot_sizing_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](lot_sizing_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](lot_sizing_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](lot_sizing_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](lot_sizing_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 4x10 | 6x15 | 10x20 |
| --- | ---: | ---: | ---: |
| wingopt-pseudocost | ✓ 0.023 s(2/2) | ✓ 0.204 s(2/2) | ✓ 0.393 s(2/2) |
| wingopt-norins | ✓ 0.024 s(2/2) | ✓ 0.277 s(2/2) | ✓ 0.463 s(2/2) |
| wingopt-nooneopt | ✓ 0.034 s(2/2) | ✓ 0.331 s(2/2) | ✓ 0.526 s(2/2) |
| wingopt-covercuts-nolifting | ✓ 0.037 s(2/2) | ✓ 0.339 s(2/2) | ✓ 0.528 s(2/2) |
| wingopt-nofixpropagate | ✓ 0.033 s(2/2) | ✓ 0.337 s(2/2) | ✓ 0.525 s(2/2) |
| wingopt-nointegrality | ✓ 0.034 s(2/2) | ✓ 0.335 s(2/2) | ✓ 0.533 s(2/2) |
| wingopt-covercuts | ✓ 0.037 s(2/2) | ✓ 0.351 s(2/2) | ✓ 0.526 s(2/2) |
| wingopt-nosymmetry | ✓ 0.034 s(2/2) | ✓ 0.346 s(2/2) | ✓ 0.545 s(2/2) |
| wingopt-nolockrounding | ✓ 0.037 s(2/2) | ✓ 0.342 s(2/2) | ✓ 0.532 s(2/2) |
| wingopt-nofixresolve | ✓ 0.035 s(2/2) | ✓ 0.334 s(2/2) | ✓ 0.595 s(2/2) |
| wingopt-nodivebacktracking | ✓ 0.037 s(2/2) | ✓ 0.344 s(2/2) | ✓ 0.568 s(2/2) |
| wingopt-norounding | ✓ 0.035 s(2/2) | ✓ 0.338 s(2/2) | ✓ 0.554 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 4x10 | 6x15 | 10x20 |
| --- | ---: | ---: | ---: |
| wingopt-nomircuts | ✓ 0.035 s(2/2) | ✓ 0.367 s(2/2) | ✓ 0.544 s(2/2) |
| wingopt-noexactlyone | ✓ 0.034 s(2/2) | ✓ 0.418 s(2/2) | ✓ 0.540 s(2/2) |
| wingopt-most-fractional | ✓ 0.023 s(2/2) | ✓ 0.230 s(2/2) | ✓ 0.555 s(2/2) |
| wingopt-nopropagation | ✓ 0.051 s(2/2) | ✓ 0.371 s(2/2) | ✓ 0.578 s(2/2) |
| wingopt | ✓ 0.035 s(2/2) | ✓ 0.385 s(2/2) | ✓ 0.634 s(2/2) |
| wingopt-big-m | ✓ 0.043 s(2/2) | ✓ 0.422 s(2/2) | ✓ 0.610 s(2/2) |
| wingopt-depth-first | ✓ 0.044 s(2/2) | ✓ 0.396 s(2/2) | ✓ 0.695 s(2/2) |
| wingopt-first | ✓ 0.025 s(2/2) | ✓ 0.292 s(2/2) | ✓ 0.736 s(2/2) |
| scip | ✓ 0.236 s(2/2) | ✓ 0.654 s(2/2) | ✓ 0.622 s(2/2) |
| cpsat | ✓ 0.080 s(2/2) | ✓ 0.688 s(2/2) | ✓ 1.980 s(2/2) |
| highs | ✓ 0.097 s(2/2) | ✓ 0.911 s(2/2) | ✓ 1.089 s(2/2) |
| highs-big-m | ✓ 0.095 s(2/2) | ✓ 0.763 s(2/2) | ✓ 1.213 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 4x10 | 6x15 | 10x20 |
| --- | ---: | ---: | ---: |
| wingopt-mircuts | ✓ 0.071 s(2/2) | ✓ 0.706 s(2/2) | ✓ 5.658 s(2/2) |
| wingopt-nowarm | ✓ 0.129 s(2/2) | ✓ 1.931 s(2/2) | ✓ 4.142 s(2/2) |
| cbc | ✓ 0.154 s(2/2) | ✓ 0.801 s(2/2) | △ 1.186 s(1/2) |
| wingopt-nopathcuts | ✓ 0.045 s(2/2) | ✓ 0.523 s(2/2) | △実行可能(最適と未証明) |
| glpk | ✓ 0.194 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| wingopt-cp | —非対応 | —非対応 | —非対応 |
| wingopt-ls | —非対応 | —非対応 | —非対応 |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:正しさの食い違い
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- cbc | 10x20 | seed 1:制約の違反 90 件、目的値の食い違い 0 件

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | lot_sizing |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 4x10・6x15・10x20 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T00:35:43+00:00 〜 2026-11-11T00:56:01+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
