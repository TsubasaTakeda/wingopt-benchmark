---
marp: true
paginate: true
title: "generalized_assignment_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# generalized_assignment_mip

一般化割当問題(0-1 だけの MIP。型 D)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は cpsat(解けた数 6/6、時間の幾何平均 0.696 s)。
- wingopt で最も良いのは wingopt-first(解けた数 6/6、シフト付きの時間で cpsat の 1.9 倍)。
- 最も大きい 5x25 で最速は cpsat(2.774 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cpsat | 6/6 | 0.696 s | 1.156 s | - |
| 2 | wingopt-first | 6/6 | 1.247 s | 2.170 s | 83,390 |
| 3 | scip | 6/6 | 1.191 s | 2.293 s | 8,600 |
| 4 | highs | 6/6 | 1.912 s | 2.475 s | 28,093 |
| 5 | glpk | 6/6 | 1.985 s | 6.055 s | 77,811 |
| 6 | cbc | 6/6 | 3.265 s | 6.353 s | 147,872 |
| 7 | wingopt | 4/6 | 4.252 s | 23.4 s | 410,668 |
| 8 | wingopt-depth-first | 3/6 | 4.007 s | 25.6 s | 865,857 |
| 9 | wingopt-norounding | 2/6 | 0.471 s | 27.2 s | 30,576 |
| 10 | wingopt-nointegrality | 2/6 | 0.485 s | 27.2 s | 33,216 |
| 11 | wingopt-nowarm | 2/6 | 1.010 s | 27.8 s | 175,738 |
| 12 | wingopt-nopropagation | 2/6 | 4.412 s | 32.4 s | 288,716 |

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

仕事のそれぞれを、容量のある担当のちょうど 1 人に割り当てて、費用の合計を最小にする問題です。担当によって、同じ仕事でも費用と使う資源(時間)が違います。割り当ての等式と容量の不等式が組み合わさるため、上下限の伝播と、実行可能な割り当てを早く見つける工夫が効きます。(解説:[generalized_assignment.md](../problems/generalized_assignment.md))

![解の例](generalized_assignment_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cpsat | Google | `assignment/cpsat` | cpsat | 既定 | ✓最適 6 |
| wingopt-first | wingopt | `assignment/wingopt` | wingopt.mip | mip.branching=first | ✓最適 6 |
| scip | SCIP | `assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| highs | HiGHS | `assignment/highspy` | highs | 既定 | ✓最適 6 |
| glpk | GLPK | `assignment/glpk` | glpk | 既定 | ✓最適 6 |
| cbc | COIN-OR | `assignment/pulp` | cbc | 既定 | ✓最適 6 |
| wingopt | wingopt | `assignment/wingopt` | wingopt.mip | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-depth-first | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 3 △実行可能(最適と未証明) 3 |
| wingopt-norounding | wingopt | `assignment/wingopt` | wingopt.mip | mip.rounding=False | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-nointegrality | wingopt | `assignment/wingopt` | wingopt.mip | mip.objective_integrality=False | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-nowarm | wingopt | `assignment/wingopt` | wingopt.mip | mip.warm_start=False | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-nopropagation | wingopt | `assignment/wingopt` | wingopt.mip | mip.propagation=False | △実行可能(最適と未証明) 4 ✓最適 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-lp | wingopt | `assignment/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| glop | Google | `assignment/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `assignment/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `assignment/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](generalized_assignment_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](generalized_assignment_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](generalized_assignment_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](generalized_assignment_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](generalized_assignment_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 5x15 | 5x20 | 5x25 |
| --- | ---: | ---: | ---: |
| cpsat | ✓ 0.188 s(2/2) | ✓ 0.702 s(2/2) | ✓ 2.549 s(2/2) |
| wingopt-first | ✓ 0.228 s(2/2) | ✓ 2.122 s(2/2) | ✓ 4.000 s(2/2) |
| scip | ✓ 0.305 s(2/2) | ✓ 1.237 s(2/2) | ✓ 4.477 s(2/2) |
| highs | ✓ 0.621 s(2/2) | ✓ 2.498 s(2/2) | ✓ 4.510 s(2/2) |
| glpk | ✓ 0.142 s(2/2) | ✓ 4.000 s(2/2) | ✓ 13.8 s(2/2) |
| cbc | ✓ 0.494 s(2/2) | ✓ 3.852 s(2/2) | ✓ 18.3 s(2/2) |
| wingopt | ✓ 0.440 s(2/2) | △ 41.6 s(1/2) | △ 40.5 s(1/2) |
| wingopt-depth-first | ✓ 1.338 s(2/2) | △ 36.0 s(1/2) | △実行可能(最適と未証明) |
| wingopt-norounding | ✓ 0.471 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-nointegrality | ✓ 0.485 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-nowarm | ✓ 1.010 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-nopropagation | ✓ 4.412 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 5x15 | 5x20 | 5x25 |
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
| 問題 | generalized_assignment |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 5x15・5x20・5x25 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-03T05:00:00+00:00 〜 2026-11-03T05:30:15+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `cd0ae5f143d74fbd5712efb97a1aeb19cb1c4659+dirty`・wingopt `cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)` |
