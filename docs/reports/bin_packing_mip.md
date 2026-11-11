---
marp: true
paginate: true
title: "bin_packing_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# bin_packing_mip

箱詰め問題(箱の数 → 最大の積載量の辞書式。品物 14〜20 個)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は highs(解けた数 6/6、時間の幾何平均 0.446 s)。
- wingopt で最も良いのは wingopt-first(解けた数 5/6、シフト付きの時間で highs の 12.9 倍)。
- 最も大きい items20 で最速は wingopt-nosymmetry(0.026 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | highs | 6/6 | 0.446 s | 0.603 s | 6,043 |
| 2 | cpsat | 6/6 | 0.323 s | 0.910 s | - |
| 3 | scip | 6/6 | 0.888 s | 3.185 s | 55,469 |
| 4 | wingopt-first | 5/6 | 0.474 s | 7.791 s | 144,579 |
| 5 | wingopt-depth-first | 5/6 | 0.841 s | 8.177 s | 162,228 |
| 6 | wingopt-most-fractional | 5/6 | 0.641 s | 8.198 s | 164,173 |
| 7 | wingopt-mircuts | 5/6 | 0.841 s | 8.238 s | 155,773 |
| 8 | wingopt-pseudocost | 5/6 | 0.845 s | 8.390 s | 135,841 |
| 9 | wingopt-norins | 5/6 | 1.036 s | 9.430 s | 185,624 |
| 10 | wingopt-covercuts-nolifting | 5/6 | 1.043 s | 9.654 s | 273,779 |
| 11 | wingopt-noexactlyone | 5/6 | 1.067 s | 9.667 s | 240,771 |
| 12 | wingopt-covercuts | 5/6 | 1.078 s | 9.701 s | 274,735 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt | 5/6 | 1.166 s | 9.731 s | 240,771 |
| 14 | wingopt-norounding | 5/6 | 1.303 s | 9.784 s | 240,771 |
| 15 | wingopt-nomircuts | 5/6 | 1.090 s | 9.815 s | 240,771 |
| 16 | wingopt-nofixpropagate | 5/6 | 1.092 s | 9.836 s | 240,724 |
| 17 | wingopt-nodivebacktracking | 5/6 | 1.662 s | 9.935 s | 243,541 |
| 18 | cbc | 4/6 | 0.329 s | 9.708 s | 3,132 |
| 19 | wingopt-nowarm | 4/6 | 0.367 s | 10.3 s | 117,120 |
| 20 | wingopt-nopropagation | 4/6 | 4.412 s | 17.5 s | 409,984 |
| 21 | wingopt-nointegrality | 3/6 | 1.077 s | 18.1 s | 42,943 |
| 22 | wingopt-nosymmetry | 3/6 | 0.380 s | 23.1 s | 313,279 |
| 23 | glpk | 1/6 | 9.665 s | 46.6 s | 155,608 |
| 24 | wingopt-lp | 0/6 | - | 60.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-cp | 0/6 | - | 60.0 s | - |
| 26 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 27 | glop | 0/6 | - | 60.0 s | - |
| 28 | pdlp | 0/6 | - | 60.0 s | - |
| 29 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

大きさの違う品物を、同じ容量の箱にできるだけ少ない数で詰める問題です。(解説:[bin_packing.md](../problems/bin_packing.md))

![解の例](bin_packing_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs | HiGHS | `assignment/highspy` | highs | 既定 | ✓最適 6 |
| cpsat | Google | `assignment/cpsat` | cpsat | 既定 | ✓最適 6 |
| scip | SCIP | `assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| wingopt-first | wingopt | `assignment/wingopt` | wingopt.mip | mip.branching=first | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-depth-first | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-most-fractional | wingopt | `assignment/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-mircuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.mir_cuts=on | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-pseudocost | wingopt | `assignment/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-norins | wingopt | `assignment/wingopt` | wingopt.mip | mip.rins=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-covercuts-nolifting | wingopt | `assignment/wingopt` | wingopt.mip | mip.cover_cuts=True, mip.cover_lifting=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-noexactlyone | wingopt | `assignment/wingopt` | wingopt.mip | mip.exactly_one=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-covercuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.cover_cuts=True | ✓最適 5 △実行可能(最適と未証明) 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt | wingopt | `assignment/wingopt` | wingopt.mip | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-norounding | wingopt | `assignment/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nomircuts | wingopt | `assignment/wingopt` | wingopt.mip | mip.mir_cuts=off | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nofixpropagate | wingopt | `assignment/wingopt` | wingopt.mip | mip.fix_propagate=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nodivebacktracking | wingopt | `assignment/wingopt` | wingopt.mip | mip.dive_backtracking=False | ✓最適 5 △実行可能(最適と未証明) 1 |
| cbc | COIN-OR | `assignment/pulp` | cbc | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nowarm | wingopt | `assignment/wingopt` | wingopt.mip | mip.warm_start=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nopropagation | wingopt | `assignment/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nointegrality | wingopt | `assignment/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 3 △実行可能(最適と未証明) 3 |
| wingopt-nosymmetry | wingopt | `assignment/wingopt` | wingopt.mip | mip.symmetry=False | △実行可能(最適と未証明) 3 ✓最適 3 |
| glpk | GLPK | `assignment/glpk` | glpk | 既定 | △実行可能(最適と未証明) 5 ✓最適 1 |
| wingopt-lp | wingopt | `assignment/wingopt` | wingopt.lp | 既定 | —非対応 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp | wingopt | `assignment/wingopt` | wingopt.cp | 既定 | —非対応 6 |
| wingopt-ls | wingopt | `assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 6 |
| glop | Google | `assignment/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `assignment/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `assignment/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](bin_packing_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](bin_packing_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](bin_packing_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](bin_packing_mip/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | items14 | items17 | items20 |
| --- | ---: | ---: | ---: |
| highs | ✓ 0.338 s(2/2) | ✓ 0.294 s(2/2) | ✓ 0.894 s(2/2) |
| cpsat | ✓ 0.376 s(2/2) | ✓ 0.270 s(2/2) | ✓ 0.331 s(2/2) |
| scip | ✓ 0.983 s(2/2) | ✓ 0.629 s(2/2) | ✓ 1.131 s(2/2) |
| wingopt-first | ✓ 0.400 s(2/2) | ✓ 1.903 s(2/2) | △ 0.041 s(1/2) |
| wingopt-depth-first | ✓ 0.817 s(2/2) | ✓ 2.176 s(2/2) | △ 0.133 s(1/2) |
| wingopt-most-fractional | ✓ 1.072 s(2/2) | ✓ 1.303 s(2/2) | △ 0.056 s(1/2) |
| wingopt-mircuts | ✓ 0.831 s(2/2) | ✓ 2.048 s(2/2) | △ 0.145 s(1/2) |
| wingopt-pseudocost | ✓ 1.061 s(2/2) | ✓ 2.883 s(2/2) | △ 0.046 s(1/2) |
| wingopt-norins | ✓ 1.119 s(2/2) | ✓ 2.709 s(2/2) | △ 0.130 s(1/2) |
| wingopt-covercuts-nolifting | ✓ 0.783 s(2/2) | ✓ 8.260 s(2/2) | △ 0.029 s(1/2) |
| wingopt-noexactlyone | ✓ 1.193 s(2/2) | ✓ 2.758 s(2/2) | △ 0.128 s(1/2) |
| wingopt-covercuts | ✓ 0.780 s(2/2) | ✓ 8.777 s(2/2) | △ 0.031 s(1/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | items14 | items17 | items20 |
| --- | ---: | ---: | ---: |
| wingopt | ✓ 1.243 s(2/2) | ✓ 2.732 s(2/2) | △ 0.187 s(1/2) |
| wingopt-norounding | ✓ 1.245 s(2/2) | ✓ 4.090 s(2/2) | △ 0.145 s(1/2) |
| wingopt-nomircuts | ✓ 1.229 s(2/2) | ✓ 2.829 s(2/2) | △ 0.127 s(1/2) |
| wingopt-nofixpropagate | ✓ 1.224 s(2/2) | ✓ 2.832 s(2/2) | △ 0.129 s(1/2) |
| wingopt-nodivebacktracking | ✓ 1.209 s(2/2) | ✓ 5.021 s(2/2) | △ 0.344 s(1/2) |
| cbc | ✓ 0.260 s(2/2) | △ 0.147 s(1/2) | △ 1.176 s(1/2) |
| wingopt-nowarm | ✓ 1.536 s(2/2) | △ 0.166 s(1/2) | △ 0.046 s(1/2) |
| wingopt-nopropagation | ✓ 6.416 s(2/2) | △ 21.6 s(1/2) | △ 0.426 s(1/2) |
| wingopt-nointegrality | ✓ 0.911 s(2/2) | △ 1.505 s(1/2) | △実行可能(最適と未証明) |
| wingopt-nosymmetry | △ 27.8 s(1/2) | △ 0.075 s(1/2) | △ 0.026 s(1/2) |
| glpk | △ 9.665 s(1/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | items14 | items17 | items20 |
| --- | ---: | ---: | ---: |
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
| 問題 | bin_packing |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | items14・items17・items20 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T00:56:07+00:00 〜 2026-11-11T01:48:04+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
