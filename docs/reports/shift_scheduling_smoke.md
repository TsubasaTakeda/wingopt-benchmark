---
marp: true
paginate: true
title: "shift_scheduling_smoke"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# shift_scheduling_smoke

シフト計画問題の最小構成(数名・1 週間)で、全ソルバーが既定の構成を時間内に解けるかを確かめる

## 結論

- 最も良い方式は wingopt-cp-noshift(解けた数 2/2、時間の幾何平均 0.62 ms)。
- wingopt の wingopt-cp-noshift が最も良い方式。
- 最も大きい 6x7 で最速は wingopt-cp-geometric(0.76 ms)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-cp-noshift | 2/2 | 0.62 ms | 0.63 ms | 1,084 |
| 2 | wingopt-cp-cardinality | 2/2 | 0.79 ms | 0.79 ms | 1,084 |
| 3 | wingopt-cp-nolns | 2/2 | 0.83 ms | 0.84 ms | 1,084 |
| 4 | wingopt-cp-lns-random | 2/2 | 0.87 ms | 0.87 ms | 1,084 |
| 5 | wingopt-cp-geometric | 2/2 | 0.88 ms | 0.89 ms | 1,084 |
| 6 | wingopt-cp-luby | 2/2 | 0.90 ms | 0.91 ms | 1,084 |
| 7 | wingopt-cp-norestarts | 2/2 | 0.85 ms | 0.92 ms | 1,084 |
| 8 | wingopt-cp-lower | 2/2 | 1.06 ms | 1.20 ms | 2,104 |
| 9 | glpk | 2/2 | 1.44 ms | 1.47 ms | 76 |
| 10 | wingopt-cp | 2/2 | 1.38 ms | 1.53 ms | 1,084 |
| 11 | wingopt-pseudocost | 2/2 | 4.09 ms | 4.44 ms | 130 |
| 12 | wingopt-most-fractional | 2/2 | 4.66 ms | 6.05 ms | 130 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt | 2/2 | 6.57 ms | 7.65 ms | 152 |
| 14 | scip | 2/2 | 8.88 ms | 9.60 ms | 19 |
| 15 | highs | 2/2 | 0.020 s | 0.020 s | 26 |
| 16 | cpsat | 2/2 | 0.018 s | 0.020 s | - |
| 17 | cbc | 2/2 | 0.025 s | 0.025 s | 0 |
| 18 | wingopt-cp-linear-bound | 1/2 | 0.073 s | 4.193 s | 259,403 |
| 19 | wingopt-lp | 0/2 | - | 10.000 s | - |
| 20 | wingopt-ls | 0/2 | - | 10.000 s | - |
| 21 | glop | 0/2 | - | 10.000 s | - |
| 22 | pdlp | 0/2 | - | 10.000 s | - |
| 23 | clp | 0/2 | - | 10.000 s | - |

---


## 問題

対象期間の日ごとに、メンバーをシフト種別(または「休み」)にちょうど 1 つ割り当てて、役職ごとの必要人数を満たしながら、人件費や希望の反映度といった目的を最適化する問題です。割当の等式はどの問題でも同じ形ですが、連勤の上限・休息間隔・NG ペア・公平性など、現場でよく効く制約・目的項の**候補が多く、どれを有効にするかを実行時(YAML の `variants`)で選ぶ**点がこの問題の特徴です。定式化そのものは一般化割当問題に近い単純な 0-1 の等式・不等式なので、候補が増えたときに探索の速さがどれだけ落ちるかを見るのに向いています。(解説:[shift_scheduling.md](../problems/shift_scheduling.md))

![解の例](shift_scheduling_smoke/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-noshift | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.shift_costs=False | ✓最適 2 |
| wingopt-cp-cardinality | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=cardinality | ✓最適 2 |
| wingopt-cp-nolns | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=off | ✓最適 2 |
| wingopt-cp-lns-random | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.lns=random | ✓最適 2 |
| wingopt-cp-geometric | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restart_interval=geometric | ✓最適 2 |
| wingopt-cp-luby | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restart_interval=luby | ✓最適 2 |
| wingopt-cp-norestarts | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restarts=False | ✓最適 2 |
| wingopt-cp-lower | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.value_selection=lower | ✓最適 2 |
| glpk | GLPK | `daily_assignment/glpk` | glpk | 既定 | ✓最適 2 |
| wingopt-cp | wingopt | `daily_assignment/wingopt` | wingopt.cp | 既定 | ✓最適 2 |
| wingopt-pseudocost | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 2 |
| wingopt-most-fractional | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt | wingopt | `daily_assignment/wingopt` | wingopt.mip | 既定 | ✓最適 2 |
| scip | SCIP | `daily_assignment/pyscipopt` | scip | 既定 | ✓最適 2 |
| highs | HiGHS | `daily_assignment/highspy` | highs | 既定 | ✓最適 2 |
| cpsat | Google | `daily_assignment/cpsat` | cpsat | 既定 | ✓最適 2 |
| cbc | COIN-OR | `daily_assignment/pulp` | cbc | 既定 | ✓最適 2 |
| wingopt-cp-linear-bound | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.cost_bound=linear | ✓最適 1 △実行可能(最適と未証明) 1 |
| wingopt-lp | wingopt | `daily_assignment/wingopt` | wingopt.lp | 既定 | —非対応 2 |
| wingopt-ls | wingopt | `daily_assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 2 |
| glop | Google | `daily_assignment/ortools` | glop | 既定 | —非対応 2 |
| pdlp | Google | `daily_assignment/ortools` | pdlp | 既定 | —非対応 2 |
| clp | COIN-OR | `daily_assignment/ortools` | clp | 既定 | —非対応 2 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](shift_scheduling_smoke/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](shift_scheduling_smoke/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](shift_scheduling_smoke/scaling.svg)

---

## 詳細:反復回数

![反復回数](shift_scheduling_smoke/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](shift_scheduling_smoke/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 4x7 | 6x7 |
| --- | ---: | ---: |
| wingopt-cp-noshift | ✓ 0.48 ms(1/1) | ✓ 0.79 ms(1/1) |
| wingopt-cp-cardinality | ✓ 0.69 ms(1/1) | ✓ 0.90 ms(1/1) |
| wingopt-cp-nolns | ✓ 0.67 ms(1/1) | ✓ 1.02 ms(1/1) |
| wingopt-cp-lns-random | ✓ 0.95 ms(1/1) | ✓ 0.79 ms(1/1) |
| wingopt-cp-geometric | ✓ 1.02 ms(1/1) | ✓ 0.76 ms(1/1) |
| wingopt-cp-luby | ✓ 0.98 ms(1/1) | ✓ 0.83 ms(1/1) |
| wingopt-cp-norestarts | ✓ 0.57 ms(1/1) | ✓ 1.26 ms(1/1) |
| wingopt-cp-lower | ✓ 0.64 ms(1/1) | ✓ 1.77 ms(1/1) |
| glpk | ✓ 1.21 ms(1/1) | ✓ 1.72 ms(1/1) |
| wingopt-cp | ✓ 2.17 ms(1/1) | ✓ 0.88 ms(1/1) |
| wingopt-pseudocost | ✓ 2.72 ms(1/1) | ✓ 6.17 ms(1/1) |
| wingopt-most-fractional | ✓ 2.19 ms(1/1) | ✓ 9.90 ms(1/1) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 4x7 | 6x7 |
| --- | ---: | ---: |
| wingopt | ✓ 3.73 ms(1/1) | ✓ 0.012 s(1/1) |
| scip | ✓ 5.95 ms(1/1) | ✓ 0.013 s(1/1) |
| highs | ✓ 0.020 s(1/1) | ✓ 0.020 s(1/1) |
| cpsat | ✓ 0.012 s(1/1) | ✓ 0.029 s(1/1) |
| cbc | ✓ 0.025 s(1/1) | ✓ 0.025 s(1/1) |
| wingopt-cp-linear-bound | ✓ 0.073 s(1/1) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| glop | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 |
| clp | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | shift_scheduling |
| 時間制限 | 10.0 秒(total) |
| スレッド数 | 1 |
| seed | 0(繰り返し 1 回) |
| インスタンス | 4x7・6x7 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T03:03:55+00:00 〜 2026-11-11T03:06:35+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
