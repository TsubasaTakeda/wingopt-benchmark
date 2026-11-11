---
marp: true
paginate: true
title: "shift_scheduling_tightness"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# shift_scheduling_tightness

シフト計画問題のタイトネスを 0.6〜1.0 で振り、実行可能解を見つける速さと解けた数を全ソルバーで比べる

## 結論

- 最も良い方式は glpk(解けた数 8/8、時間の幾何平均 0.016 s)。
- wingopt で最も良いのは wingopt-pseudocost(解けた数 8/8、シフト付きの時間で glpk の 6.5 倍)。
- 最も大きい t100 で最速は glpk(0.016 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glpk | 8/8 | 0.016 s | 0.017 s | 974 |
| 2 | highs | 8/8 | 0.076 s | 0.077 s | 492 |
| 3 | cbc | 8/8 | 0.094 s | 0.096 s | 0 |
| 4 | scip | 8/8 | 0.105 s | 0.106 s | 522 |
| 5 | wingopt-pseudocost | 8/8 | 0.109 s | 0.110 s | 1,499 |
| 6 | wingopt-most-fractional | 8/8 | 0.112 s | 0.114 s | 1,499 |
| 7 | wingopt | 8/8 | 0.123 s | 0.125 s | 1,538 |
| 8 | wingopt-cp-geometric | 3/8 | 0.640 s | 15.3 s | 4,395,869 |
| 9 | wingopt-cp-lns-random | 3/8 | 0.609 s | 15.3 s | 4,678,827 |
| 10 | wingopt-cp-nolns | 3/8 | 0.609 s | 15.4 s | 4,406,616 |
| 11 | wingopt-cp | 3/8 | 0.726 s | 15.5 s | 5,067,141 |
| 12 | wingopt-cp-cardinality | 3/8 | 0.665 s | 15.5 s | 5,067,141 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-cp-noshift | 3/8 | 0.695 s | 15.6 s | 5,067,141 |
| 14 | wingopt-cp-norestarts | 3/8 | 0.706 s | 15.8 s | 5,791,542 |
| 15 | wingopt-cp-lower | 3/8 | 1.790 s | 16.4 s | 7,539,047 |
| 16 | wingopt-cp-luby | 3/8 | 1.210 s | 17.5 s | 11,836,894 |
| 17 | cpsat | 2/8 | 9.765 s | 23.7 s | - |
| 18 | wingopt-lp | 0/8 | - | 30.0 s | - |
| 19 | wingopt-cp-linear-bound | 0/8 | - | 30.0 s | - |
| 20 | wingopt-ls | 0/8 | - | 30.0 s | - |
| 21 | glop | 0/8 | - | 30.0 s | - |
| 22 | pdlp | 0/8 | - | 30.0 s | - |
| 23 | clp | 0/8 | - | 30.0 s | - |

---


## 問題

対象期間の日ごとに、メンバーをシフト種別(または「休み」)にちょうど 1 つ割り当てて、役職ごとの必要人数を満たしながら、人件費や希望の反映度といった目的を最適化する問題です。割当の等式はどの問題でも同じ形ですが、連勤の上限・休息間隔・NG ペア・公平性など、現場でよく効く制約・目的項の**候補が多く、どれを有効にするかを実行時(YAML の `variants`)で選ぶ**点がこの問題の特徴です。定式化そのものは一般化割当問題に近い単純な 0-1 の等式・不等式なので、候補が増えたときに探索の速さがどれだけ落ちるかを見るのに向いています。(解説:[shift_scheduling.md](../problems/shift_scheduling.md))

![解の例](shift_scheduling_tightness/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `daily_assignment/glpk` | glpk | 既定 | ✓最適 8 |
| highs | HiGHS | `daily_assignment/highspy` | highs | 既定 | ✓最適 8 |
| cbc | COIN-OR | `daily_assignment/pulp` | cbc | 既定 | ✓最適 8 |
| scip | SCIP | `daily_assignment/pyscipopt` | scip | 既定 | ✓最適 8 |
| wingopt-pseudocost | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 8 |
| wingopt-most-fractional | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 8 |
| wingopt | wingopt | `daily_assignment/wingopt` | wingopt.mip | 既定 | ✓最適 8 |
| wingopt-cp-geometric | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restart_interval=geometric | △実行可能(最適と未証明) 5 ✓最適 3 |
| wingopt-cp-lns-random | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=random | △実行可能(最適と未証明) 5 ✓最適 3 |
| wingopt-cp-nolns | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off | △実行可能(最適と未証明) 5 ✓最適 3 |
| wingopt-cp | wingopt | `daily_assignment/wingopt` | wingopt.cp | 既定 | △実行可能(最適と未証明) 5 ✓最適 3 |
| wingopt-cp-cardinality | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality | △実行可能(最適と未証明) 5 ✓最適 3 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-noshift | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False | △実行可能(最適と未証明) 5 ✓最適 3 |
| wingopt-cp-norestarts | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restarts=False | △実行可能(最適と未証明) 5 ✓最適 3 |
| wingopt-cp-lower | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower | △実行可能(最適と未証明) 5 ✓最適 3 |
| wingopt-cp-luby | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restart_interval=luby | △実行可能(最適と未証明) 5 ✓最適 3 |
| cpsat | Google | `daily_assignment/cpsat` | cpsat | 既定 | △実行可能(最適と未証明) 6 ✓最適 2 |
| wingopt-lp | wingopt | `daily_assignment/wingopt` | wingopt.lp | 既定 | —非対応 8 |
| wingopt-cp-linear-bound | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear | △実行可能(最適と未証明) 8 |
| wingopt-ls | wingopt | `daily_assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 8 |
| glop | Google | `daily_assignment/ortools` | glop | 既定 | —非対応 8 |
| pdlp | Google | `daily_assignment/ortools` | pdlp | 既定 | —非対応 8 |
| clp | COIN-OR | `daily_assignment/ortools` | clp | 既定 | —非対応 8 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](shift_scheduling_tightness/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](shift_scheduling_tightness/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](shift_scheduling_tightness/scaling.svg)

---

## 詳細:反復回数

![反復回数](shift_scheduling_tightness/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](shift_scheduling_tightness/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | t60 | t80 | t90 | t100 |
| --- | ---: | ---: | ---: | ---: |
| glpk | ✓ 0.017 s(2/2) | ✓ 0.017 s(2/2) | ✓ 0.015 s(2/2) | ✓ 0.015 s(2/2) |
| highs | ✓ 0.069 s(2/2) | ✓ 0.087 s(2/2) | ✓ 0.078 s(2/2) | ✓ 0.073 s(2/2) |
| cbc | ✓ 0.092 s(2/2) | ✓ 0.098 s(2/2) | ✓ 0.086 s(2/2) | ✓ 0.099 s(2/2) |
| scip | ✓ 0.114 s(2/2) | ✓ 0.102 s(2/2) | ✓ 0.109 s(2/2) | ✓ 0.095 s(2/2) |
| wingopt-pseudocost | ✓ 0.110 s(2/2) | ✓ 0.111 s(2/2) | ✓ 0.093 s(2/2) | ✓ 0.123 s(2/2) |
| wingopt-most-fractional | ✓ 0.112 s(2/2) | ✓ 0.099 s(2/2) | ✓ 0.100 s(2/2) | ✓ 0.141 s(2/2) |
| wingopt | ✓ 0.121 s(2/2) | ✓ 0.122 s(2/2) | ✓ 0.115 s(2/2) | ✓ 0.136 s(2/2) |
| wingopt-cp-geometric | △ 0.035 s(1/2) | △ 2.754 s(1/2) | △ 2.747 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-lns-random | △ 0.028 s(1/2) | △ 2.934 s(1/2) | △ 2.766 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-nolns | △ 0.026 s(1/2) | △ 3.509 s(1/2) | △ 2.446 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp | △ 0.038 s(1/2) | △ 3.139 s(1/2) | △ 3.174 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-cardinality | △ 0.027 s(1/2) | △ 3.220 s(1/2) | △ 3.326 s(1/2) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | t60 | t80 | t90 | t100 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-cp-noshift | △ 0.029 s(1/2) | △ 3.236 s(1/2) | △ 3.528 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-norestarts | △ 0.025 s(1/2) | △ 3.802 s(1/2) | △ 3.776 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-lower | △ 0.221 s(1/2) | △ 5.360 s(1/2) | △ 4.844 s(1/2) | △実行可能(最適と未証明) |
| wingopt-cp-luby | △ 0.029 s(1/2) | △ 7.918 s(1/2) | △ 7.846 s(1/2) | △実行可能(最適と未証明) |
| cpsat | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) | ✓ 9.765 s(2/2) |
| wingopt-lp | —非対応 | —非対応 | —非対応 | —非対応 |
| wingopt-cp-linear-bound | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| glop | —非対応 | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | shift_scheduling |
| 時間制限 | 30.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | t60・t80・t90・t100 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T04:26:25+00:00 〜 2026-11-11T05:10:56+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
