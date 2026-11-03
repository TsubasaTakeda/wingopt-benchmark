---
marp: true
paginate: true
title: "multi_knapsack_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# multi_knapsack_mip

多次元ナップサック問題(0-1 だけの MIP)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は cbc(解けた数 6/6、時間の幾何平均 2.965 s)。
- wingopt で最も良いのは wingopt-nopropagation(解けた数 4/6、シフト付きの時間で cbc の 2.3 倍)。
- 最も大きい 100x10 で最速は scip(27.5 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cbc | 6/6 | 2.965 s | 7.312 s | 419,526 |
| 2 | scip | 5/6 | 3.513 s | 11.3 s | 66,907 |
| 3 | cpsat | 5/6 | 2.072 s | 11.7 s | - |
| 4 | glpk | 4/6 | 0.315 s | 10.8 s | 30,500 |
| 5 | wingopt-nopropagation | 4/6 | 1.448 s | 16.6 s | 252,235 |
| 6 | wingopt | 4/6 | 1.543 s | 16.9 s | 252,217 |
| 7 | wingopt-nointegrality | 4/6 | 1.628 s | 17.4 s | 261,419 |
| 8 | highs | 4/6 | 4.409 s | 17.4 s | 66,106 |
| 9 | wingopt-depth-first | 4/6 | 2.486 s | 19.3 s | 820,395 |
| 10 | wingopt-first | 4/6 | 2.750 s | 19.5 s | 449,116 |
| 11 | wingopt-norounding | 4/6 | 2.464 s | 22.2 s | 252,278 |
| 12 | wingopt-nowarm | 3/6 | 2.283 s | 24.5 s | 1,970,668 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 14 | glop | 0/6 | - | 60.0 s | - |
| 15 | pdlp | 0/6 | - | 60.0 s | - |
| 16 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

価値のある品物の中から、いくつかの資源(予算・人手・重さなど)の上限を全て守って、価値の合計が最大になる組み合わせを選ぶ問題です。変数は「選ぶか選ばないか」の 0-1 だけで、MIP の基本の工夫(被覆の切除平面・分枝の選び方・丸め)の効き方がよく見えます。(解説:[multi_knapsack.md](../problems/multi_knapsack.md))

![解の例](multi_knapsack_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc | COIN-OR | `binary/pulp` | cbc | 既定 | ✓最適 6 |
| scip | SCIP | `binary/pyscipopt` | scip | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| cpsat | Google | `binary/cpsat` | cpsat | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| glpk | GLPK | `binary/glpk` | glpk | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nopropagation | wingopt | `binary/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt | wingopt | `binary/wingopt` | wingopt.mip | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nointegrality | wingopt | `binary/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| highs | HiGHS | `binary/highspy` | highs | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-depth-first | wingopt | `binary/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-first | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=first | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-norounding | wingopt | `binary/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nowarm | wingopt | `binary/wingopt` | wingopt.mip | mip.warm_start=False | ✓最適 3 △実行可能(最適と未証明) 3 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-lp | wingopt | `binary/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| glop | Google | `binary/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `binary/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `binary/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](multi_knapsack_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](multi_knapsack_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](multi_knapsack_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](multi_knapsack_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](multi_knapsack_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x5 | 100x5 | 100x10 |
| --- | ---: | ---: | ---: |
| cbc | ✓ 0.252 s(2/2) | ✓ 4.168 s(2/2) | ✓ 24.8 s(2/2) |
| scip | ✓ 0.569 s(2/2) | ✓ 7.762 s(2/2) | △ 27.5 s(1/2) |
| cpsat | ✓ 0.165 s(2/2) | ✓ 5.202 s(2/2) | △ 51.9 s(1/2) |
| glpk | ✓ 0.041 s(2/2) | ✓ 2.422 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nopropagation | ✓ 0.141 s(2/2) | ✓ 14.9 s(2/2) | △実行可能(最適と未証明) |
| wingopt | ✓ 0.153 s(2/2) | ✓ 15.6 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nointegrality | ✓ 0.154 s(2/2) | ✓ 17.2 s(2/2) | △実行可能(最適と未証明) |
| highs | ✓ 1.192 s(2/2) | ✓ 16.3 s(2/2) | △実行可能(最適と未証明) |
| wingopt-depth-first | ✓ 0.249 s(2/2) | ✓ 24.8 s(2/2) | △実行可能(最適と未証明) |
| wingopt-first | ✓ 0.302 s(2/2) | ✓ 25.1 s(2/2) | △実行可能(最適と未証明) |
| wingopt-norounding | ✓ 0.169 s(2/2) | ✓ 36.0 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nowarm | ✓ 0.594 s(2/2) | △ 33.7 s(1/2) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 50x5 | 100x5 | 100x10 |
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
| 問題 | multi_knapsack |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 50x5・100x5・100x10 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-03T03:41:33+00:00 〜 2026-11-03T04:16:11+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `cd0ae5f143d74fbd5712efb97a1aeb19cb1c4659`・wingopt `cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)` |
