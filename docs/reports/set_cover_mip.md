---
marp: true
paginate: true
title: "set_cover_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# set_cover_mip

集合被覆問題(0-1 だけの MIP)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は cbc(解けた数 6/6、時間の幾何平均 1.750 s)。
- wingopt で最も良いのは wingopt(解けた数 6/6、シフト付きの時間で cbc の 1.4 倍)。
- 最も大きい unicost-100x500 で最速は wingopt-most-fractional(1.912 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cbc | 6/6 | 1.750 s | 6.817 s | 150,861 |
| 2 | wingopt | 6/6 | 2.097 s | 9.486 s | 138,556 |
| 3 | wingopt-norounding | 6/6 | 2.091 s | 9.567 s | 138,556 |
| 4 | wingopt-depth-first | 6/6 | 2.209 s | 9.594 s | 138,368 |
| 5 | wingopt-norins | 6/6 | 2.277 s | 9.728 s | 113,507 |
| 6 | wingopt-nofixpropagate | 6/6 | 2.043 s | 9.757 s | 138,600 |
| 7 | wingopt-nopropagation | 6/6 | 2.116 s | 9.906 s | 140,248 |
| 8 | wingopt-nodivebacktracking | 6/6 | 2.392 s | 10.0 s | 137,433 |
| 9 | wingopt-nomircuts | 6/6 | 2.280 s | 10.0 s | 138,556 |
| 10 | wingopt-nosymmetry | 6/6 | 2.312 s | 10.0 s | 138,556 |
| 11 | wingopt-covercuts | 6/6 | 2.393 s | 10.1 s | 139,632 |
| 12 | wingopt-noexactlyone | 6/6 | 2.228 s | 10.1 s | 138,556 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-mircuts | 6/6 | 2.338 s | 10.2 s | 139,632 |
| 14 | wingopt-covercuts-nolifting | 6/6 | 2.407 s | 10.6 s | 139,632 |
| 15 | wingopt-nooneopt | 6/6 | 2.257 s | 10.9 s | 138,556 |
| 16 | wingopt-pseudocost | 6/6 | 1.899 s | 11.6 s | 126,836 |
| 17 | wingopt-nointegrality | 6/6 | 4.199 s | 18.0 s | 317,449 |
| 18 | scip | 5/6 | 1.930 s | 11.7 s | 23,100 |
| 19 | highs | 5/6 | 2.188 s | 11.9 s | 84,071 |
| 20 | wingopt-most-fractional | 4/6 | 0.444 s | 14.7 s | 34,477 |
| 21 | wingopt-nowarm | 3/6 | 0.479 s | 20.2 s | 122,964 |
| 22 | wingopt-first | 3/6 | 0.304 s | 22.2 s | 124,058 |
| 23 | glpk | 2/6 | 0.023 s | 26.6 s | 426 |
| 24 | wingopt-lp | 0/6 | - | 60.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-cp | 0/6 | - | 60.0 s | - |
| 26 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 27 | cpsat | 0/6 | - | 60.0 s | - |
| 28 | glop | 0/6 | - | 60.0 s | - |
| 29 | pdlp | 0/6 | - | 60.0 s | - |
| 30 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

いくつかの候補(集合)のそれぞれが、どの要素を覆うかが決まっているとき、全ての要素を覆う候補の組み合わせを、費用の合計が最小になるように選ぶ問題です。変数は 0-1 だけで、制約は全て「どれか 1 つ以上を選ぶ」という形です。LP 緩和の限界の強さ・分枝の選び方・丸めの効き方を比べます。(解説:[set_cover.md](../problems/set_cover.md))

![解の例](set_cover_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc | COIN-OR | `binary/pulp` | cbc | 既定 | ✓最適 6 |
| wingopt | wingopt | `binary/wingopt` | wingopt.mip | 既定 | ✓最適 6 |
| wingopt-norounding | wingopt | `binary/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 6 |
| wingopt-depth-first | wingopt | `binary/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 6 |
| wingopt-norins | wingopt | `binary/wingopt` | wingopt.mip | mip.rins=False | ✓最適 6 |
| wingopt-nofixpropagate | wingopt | `binary/wingopt` | wingopt.mip | mip.fix_propagate=False | ✓最適 6 |
| wingopt-nopropagation | wingopt | `binary/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 6 |
| wingopt-nodivebacktracking | wingopt | `binary/wingopt` | wingopt.mip | mip.dive_backtracking=False | ✓最適 6 |
| wingopt-nomircuts | wingopt | `binary/wingopt` | wingopt.mip | mip.mir_cuts=off | ✓最適 6 |
| wingopt-nosymmetry | wingopt | `binary/wingopt` | wingopt.mip | mip.symmetry=False | ✓最適 6 |
| wingopt-covercuts | wingopt | `binary/wingopt` | wingopt.mip | mip.cover_cuts=True | ✓最適 6 |
| wingopt-noexactlyone | wingopt | `binary/wingopt` | wingopt.mip | mip.exactly_one=False | ✓最適 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-mircuts | wingopt | `binary/wingopt` | wingopt.mip | mip.mir_cuts=on | ✓最適 6 |
| wingopt-covercuts-nolifting | wingopt | `binary/wingopt` | wingopt.mip | mip.cover_cuts=True, mip.cover_lifting=False | ✓最適 6 |
| wingopt-nooneopt | wingopt | `binary/wingopt` | wingopt.mip | mip.one_opt=False | ✓最適 6 |
| wingopt-pseudocost | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 6 |
| wingopt-nointegrality | wingopt | `binary/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 6 |
| scip | SCIP | `binary/pyscipopt` | scip | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| highs | HiGHS | `binary/highspy` | highs | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-most-fractional | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nowarm | wingopt | `binary/wingopt` | wingopt.mip | mip.warm_start=False | ✓最適 3 △実行可能(最適と未証明) 3 |
| wingopt-first | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=first | ✓最適 3 △実行可能(最適と未証明) 3 |
| glpk | GLPK | `binary/glpk` | glpk | 既定 | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-lp | wingopt | `binary/wingopt` | wingopt.lp | 既定 | —非対応 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp | wingopt | `binary/wingopt` | wingopt.cp | 既定 | △実行可能(最適と未証明) 6 |
| wingopt-ls | wingopt | `binary/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 6 |
| cpsat | Google | `binary/cpsat` | cpsat | 既定 | △実行可能(最適と未証明) 6 |
| glop | Google | `binary/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `binary/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `binary/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](set_cover_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](set_cover_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](set_cover_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](set_cover_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](set_cover_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x1000 | 500x5000 | unicost-100x500 |
| --- | ---: | ---: | ---: |
| cbc | ✓ 0.050 s(2/2) | ✓ 6.840 s(2/2) | ✓ 15.5 s(2/2) |
| wingopt | ✓ 0.044 s(2/2) | ✓ 22.9 s(2/2) | ✓ 9.148 s(2/2) |
| wingopt-norounding | ✓ 0.043 s(2/2) | ✓ 23.2 s(2/2) | ✓ 9.194 s(2/2) |
| wingopt-depth-first | ✓ 0.048 s(2/2) | ✓ 22.7 s(2/2) | ✓ 9.907 s(2/2) |
| wingopt-norins | ✓ 0.050 s(2/2) | ✓ 16.1 s(2/2) | ✓ 14.7 s(2/2) |
| wingopt-nofixpropagate | ✓ 0.035 s(2/2) | ✓ 22.5 s(2/2) | ✓ 10.8 s(2/2) |
| wingopt-nopropagation | ✓ 0.042 s(2/2) | ✓ 24.2 s(2/2) | ✓ 9.328 s(2/2) |
| wingopt-nodivebacktracking | ✓ 0.051 s(2/2) | ✓ 22.4 s(2/2) | ✓ 12.0 s(2/2) |
| wingopt-nomircuts | ✓ 0.045 s(2/2) | ✓ 23.0 s(2/2) | ✓ 11.6 s(2/2) |
| wingopt-nosymmetry | ✓ 0.047 s(2/2) | ✓ 23.0 s(2/2) | ✓ 11.4 s(2/2) |
| wingopt-covercuts | ✓ 0.051 s(2/2) | ✓ 23.2 s(2/2) | ✓ 11.5 s(2/2) |
| wingopt-noexactlyone | ✓ 0.042 s(2/2) | ✓ 22.6 s(2/2) | ✓ 11.7 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x1000 | 500x5000 | unicost-100x500 |
| --- | ---: | ---: | ---: |
| wingopt-mircuts | ✓ 0.046 s(2/2) | ✓ 24.0 s(2/2) | ✓ 11.7 s(2/2) |
| wingopt-covercuts-nolifting | ✓ 0.046 s(2/2) | ✓ 25.4 s(2/2) | ✓ 11.8 s(2/2) |
| wingopt-nooneopt | ✓ 0.042 s(2/2) | ✓ 24.6 s(2/2) | ✓ 11.3 s(2/2) |
| wingopt-pseudocost | ✓ 0.030 s(2/2) | ✓ 29.1 s(2/2) | ✓ 7.878 s(2/2) |
| wingopt-nointegrality | ✓ 0.055 s(2/2) | ✓ 34.5 s(2/2) | ✓ 38.9 s(2/2) |
| scip | ✓ 0.097 s(2/2) | ✓ 15.1 s(2/2) | △ 12.5 s(1/2) |
| highs | ✓ 0.124 s(2/2) | ✓ 16.1 s(2/2) | △ 12.5 s(1/2) |
| wingopt-most-fractional | ✓ 0.027 s(2/2) | △ 28.3 s(1/2) | △ 1.912 s(1/2) |
| wingopt-nowarm | ✓ 0.097 s(2/2) | △実行可能(最適と未証明) | △ 11.7 s(1/2) |
| wingopt-first | ✓ 0.035 s(2/2) | △実行可能(最適と未証明) | △ 22.5 s(1/2) |
| glpk | ✓ 0.023 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x1000 | 500x5000 | unicost-100x500 |
| --- | ---: | ---: | ---: |
| wingopt-cp | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| cpsat | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | set_cover |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 200x1000・500x5000・unicost-100x500 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-10T22:48:07+00:00 〜 2026-11-10T23:57:37+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
