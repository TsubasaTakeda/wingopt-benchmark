---
marp: true
paginate: true
title: "shift_scheduling_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# shift_scheduling_mip

シフト計画問題(0-1 の MIP。既定の制約と辞書式目的)で、全ソルバーと wingopt の MIP・CP・局所探索を大きさごとに比べる

## 結論

- 最も良い方式は glpk(解けた数 6/6、時間の幾何平均 0.074 s)。
- wingopt で最も良いのは wingopt-pseudocost(解けた数 6/6、シフト付きの時間で glpk の 3.6 倍)。
- 最も大きい 50x28 で最速は glpk(0.210 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glpk | 6/6 | 0.074 s | 0.118 s | 2,715 |
| 2 | highs | 6/6 | 0.191 s | 0.239 s | 1,305 |
| 3 | cbc | 6/6 | 0.210 s | 0.256 s | 0 |
| 4 | wingopt-pseudocost | 6/6 | 0.321 s | 0.425 s | 3,167 |
| 5 | wingopt-most-fractional | 6/6 | 0.342 s | 0.430 s | 3,167 |
| 6 | scip | 6/6 | 0.322 s | 0.440 s | 2,008 |
| 7 | wingopt | 6/6 | 0.395 s | 0.503 s | 3,222 |
| 8 | wingopt-cp-nolns | 2/6 | 1.000 s | 28.2 s | 3,135,298 |
| 9 | wingopt-cp-geometric | 2/6 | 1.079 s | 28.3 s | 3,616,961 |
| 10 | wingopt-cp-lns-random | 2/6 | 1.198 s | 28.3 s | 3,814,910 |
| 11 | wingopt-cp | 2/6 | 1.317 s | 28.7 s | 4,167,666 |
| 12 | wingopt-cp-noshift | 2/6 | 1.293 s | 28.7 s | 4,167,666 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-cp-cardinality | 2/6 | 1.315 s | 28.7 s | 4,167,666 |
| 14 | wingopt-cp-norestarts | 2/6 | 2.993 s | 30.0 s | 5,830,416 |
| 15 | wingopt-cp-luby | 2/6 | 1.700 s | 30.3 s | 9,128,482 |
| 16 | wingopt-cp-lower | 1/6 | 4.914 s | 44.1 s | 11,219,849 |
| 17 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 18 | wingopt-cp-linear-bound | 0/6 | - | 60.0 s | - |
| 19 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 20 | cpsat | 0/6 | - | 60.0 s | - |
| 21 | glop | 0/6 | - | 60.0 s | - |
| 22 | pdlp | 0/6 | - | 60.0 s | - |
| 23 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

対象期間の日ごとに、メンバーをシフト種別(または「休み」)にちょうど 1 つ割り当てて、役職ごとの必要人数を満たしながら、人件費や希望の反映度といった目的を最適化する問題です。割当の等式はどの問題でも同じ形ですが、連勤の上限・休息間隔・NG ペア・公平性など、現場でよく効く制約・目的項の**候補が多く、どれを有効にするかを実行時(YAML の `variants`)で選ぶ**点がこの問題の特徴です。定式化そのものは一般化割当問題に近い単純な 0-1 の等式・不等式なので、候補が増えたときに探索の速さがどれだけ落ちるかを見るのに向いています。(解説:[shift_scheduling.md](../problems/shift_scheduling.md))

![解の例](shift_scheduling_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `daily_assignment/glpk` | glpk | 既定 | ✓最適 6 |
| highs | HiGHS | `daily_assignment/highspy` | highs | 既定 | ✓最適 6 |
| cbc | COIN-OR | `daily_assignment/pulp` | cbc | 既定 | ✓最適 6 |
| wingopt-pseudocost | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 6 |
| wingopt-most-fractional | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 6 |
| scip | SCIP | `daily_assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| wingopt | wingopt | `daily_assignment/wingopt` | wingopt.mip | 既定 | ✓最適 6 |
| wingopt-cp-nolns | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-cp-geometric | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restart_interval=geometric | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-cp-lns-random | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=random | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-cp | wingopt | `daily_assignment/wingopt` | wingopt.cp | 既定 | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-cp-noshift | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False | △実行可能(最適と未証明) 4 ✓最適 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-cardinality | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-cp-norestarts | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restarts=False | △実行可能(最適と未証明) 3 ✓最適 2 ✗解なし(時間切れ) 1 |
| wingopt-cp-luby | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restart_interval=luby | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-cp-lower | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower | ✗解なし(時間切れ) 4 △実行可能(最適と未証明) 1 ✓最適 1 |
| wingopt-lp | wingopt | `daily_assignment/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| wingopt-cp-linear-bound | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear | ✗解なし(時間切れ) 4 △実行可能(最適と未証明) 2 |
| wingopt-ls | wingopt | `daily_assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 6 |
| cpsat | Google | `daily_assignment/cpsat` | cpsat | 既定 | △実行可能(最適と未証明) 6 |
| glop | Google | `daily_assignment/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `daily_assignment/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `daily_assignment/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](shift_scheduling_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](shift_scheduling_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](shift_scheduling_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](shift_scheduling_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](shift_scheduling_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 12x28 | 30x28 | 50x28 |
| --- | ---: | ---: | ---: |
| glpk | ✓ 0.016 s(2/2) | ✓ 0.129 s(2/2) | ✓ 0.190 s(2/2) |
| highs | ✓ 0.076 s(2/2) | ✓ 0.217 s(2/2) | ✓ 0.427 s(2/2) |
| cbc | ✓ 0.085 s(2/2) | ✓ 0.274 s(2/2) | ✓ 0.395 s(2/2) |
| wingopt-pseudocost | ✓ 0.104 s(2/2) | ✓ 0.472 s(2/2) | ✓ 0.671 s(2/2) |
| wingopt-most-fractional | ✓ 0.124 s(2/2) | ✓ 0.497 s(2/2) | ✓ 0.647 s(2/2) |
| scip | ✓ 0.110 s(2/2) | ✓ 0.367 s(2/2) | ✓ 0.826 s(2/2) |
| wingopt | ✓ 0.144 s(2/2) | ✓ 0.529 s(2/2) | ✓ 0.810 s(2/2) |
| wingopt-cp-nolns | △ 2.389 s(1/2) | △ 0.419 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-geometric | △ 2.464 s(1/2) | △ 0.472 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-lns-random | △ 2.508 s(1/2) | △ 0.572 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp | △ 3.162 s(1/2) | △ 0.548 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-noshift | △ 3.232 s(1/2) | △ 0.517 s(1/2) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 12x28 | 30x28 | 50x28 |
| --- | ---: | ---: | ---: |
| wingopt-cp-cardinality | △ 3.231 s(1/2) | △ 0.535 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-norestarts | △ 3.760 s(1/2) | △ 2.383 s(1/2) | △実行可能(最適と未証明) ✗解なし(時間切れ) |
| wingopt-cp-luby | △ 7.018 s(1/2) | △ 0.412 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-lower | △ 4.914 s(1/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| wingopt-cp-linear-bound | △実行可能(最適と未証明) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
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
| 問題 | shift_scheduling |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 12x28・30x28・50x28 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T03:06:40+00:00 〜 2026-11-11T04:08:34+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
