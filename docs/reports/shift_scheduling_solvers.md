---
marp: true
paginate: true
title: "shift_scheduling_solvers"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# shift_scheduling_solvers

シフト計画問題の既定の構成での全ソルバー比較と、候補のオン・オフ(公平性を外す・制約を足す)による比較

## 結論

- 最も良い方式は wingopt-no-fairness(解けた数 3/3、時間の幾何平均 4.39 ms)。
- wingopt の wingopt-no-fairness が最も良い方式。
- 最も大きい 10x30 で最速は wingopt-no-fairness(4.41 ms)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-no-fairness | 3/3 | 4.39 ms | 4.41 ms | 341 |
| 2 | glpk-no-fairness | 3/3 | 8.10 ms | 8.38 ms | 293 |
| 3 | glpk | 3/3 | 0.011 s | 0.012 s | 529 |
| 4 | highs-no-fairness | 3/3 | 0.022 s | 0.022 s | 31 |
| 5 | glpk-strict | 3/3 | 0.026 s | 0.034 s | 560 |
| 6 | cbc-no-fairness | 3/3 | 0.035 s | 0.035 s | 0 |
| 7 | scip-no-fairness | 3/3 | 0.039 s | 0.045 s | 20 |
| 8 | wingopt-pseudocost | 3/3 | 0.056 s | 0.056 s | 1,150 |
| 9 | wingopt | 3/3 | 0.061 s | 0.061 s | 1,172 |
| 10 | wingopt-most-fractional | 3/3 | 0.062 s | 0.062 s | 1,150 |
| 11 | highs | 3/3 | 0.065 s | 0.065 s | 317 |
| 12 | scip | 3/3 | 0.082 s | 0.082 s | 306 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | cbc | 3/3 | 0.100 s | 0.100 s | 0 |
| 14 | wingopt-strict | 3/3 | 0.107 s | 0.109 s | 1,324 |
| 15 | highs-strict | 3/3 | 0.154 s | 0.156 s | 752 |
| 16 | scip-strict | 3/3 | 0.254 s | 0.256 s | 766 |
| 17 | cbc-strict | 3/3 | 0.275 s | 0.282 s | 0 |
| 18 | cpsat-no-fairness | 2/3 | 0.200 s | 6.481 s | - |
| 19 | wingopt-lp | 0/3 | - | 30.0 s | - |
| 20 | wingopt-cp | 0/3 | - | 30.0 s | - |
| 21 | wingopt-cp-norestarts | 0/3 | - | 30.0 s | - |
| 22 | wingopt-ls | 0/3 | - | 30.0 s | - |
| 23 | cpsat | 0/3 | - | 30.0 s | - |
| 24 | glop | 0/3 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | pdlp | 0/3 | - | 30.0 s | - |
| 26 | clp | 0/3 | - | 30.0 s | - |
| 27 | wingopt-cp-no-fairness | 0/3 | - | 30.0 s | - |
| 28 | wingopt-ls-no-fairness | 0/3 | - | 30.0 s | - |
| 29 | wingopt-cp-strict | 0/3 | - | 30.0 s | - |
| 30 | wingopt-ls-strict | 0/3 | - | 30.0 s | - |
| 31 | cpsat-strict | 0/3 | - | 30.0 s | - |

---


## 問題

対象期間の日ごとに、メンバーをシフト種別(または「休み」)にちょうど 1 つ割り当てて、役職ごとの必要人数を満たしながら、人件費や希望の反映度といった目的を最適化する問題です。割当の等式はどの問題でも同じ形ですが、連勤の上限・休息間隔・NG ペア・公平性など、現場でよく効く制約・目的項の**候補が多く、どれを有効にするかを実行時(YAML の `variants`)で選ぶ**点がこの問題の特徴です。定式化そのものは一般化割当問題に近い単純な 0-1 の等式・不等式なので、候補が増えたときに探索の速さがどれだけ落ちるかを見るのに向いています。(解説:[shift_scheduling.md](../problems/shift_scheduling.md))

![解の例](shift_scheduling_solvers/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-no-fairness | wingopt | `daily_assignment/wingopt` | wingopt.mip | 既定 | ✓最適 3 |
| glpk-no-fairness | GLPK | `daily_assignment/glpk` | glpk | 既定 | ✓最適 3 |
| glpk | GLPK | `daily_assignment/glpk` | glpk | 既定 | ✓最適 3 |
| highs-no-fairness | HiGHS | `daily_assignment/highspy` | highs | 既定 | ✓最適 3 |
| glpk-strict | GLPK | `daily_assignment/glpk` | glpk | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 3 |
| cbc-no-fairness | COIN-OR | `daily_assignment/pulp` | cbc | 既定 | ✓最適 3 |
| scip-no-fairness | SCIP | `daily_assignment/pyscipopt` | scip | 既定 | ✓最適 3 |
| wingopt-pseudocost | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 3 |
| wingopt | wingopt | `daily_assignment/wingopt` | wingopt.mip | 既定 | ✓最適 3 |
| wingopt-most-fractional | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 3 |
| highs | HiGHS | `daily_assignment/highspy` | highs | 既定 | ✓最適 3 |
| scip | SCIP | `daily_assignment/pyscipopt` | scip | 既定 | ✓最適 3 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc | COIN-OR | `daily_assignment/pulp` | cbc | 既定 | ✓最適 3 |
| wingopt-strict | wingopt | `daily_assignment/wingopt` | wingopt.mip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 3 |
| highs-strict | HiGHS | `daily_assignment/highspy` | highs | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 3 |
| scip-strict | SCIP | `daily_assignment/pyscipopt` | scip | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 3 |
| cbc-strict | COIN-OR | `daily_assignment/pulp` | cbc | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | ✓最適 3 |
| cpsat-no-fairness | Google | `daily_assignment/cpsat` | cpsat | 既定 | ✓最適 2 △実行可能(最適と未証明) 1 |
| wingopt-lp | wingopt | `daily_assignment/wingopt` | wingopt.lp | 既定 | —非対応 3 |
| wingopt-cp | wingopt | `daily_assignment/wingopt` | wingopt.cp | 既定 | △実行可能(最適と未証明) 3 |
| wingopt-cp-norestarts | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restarts=False | △実行可能(最適と未証明) 3 |
| wingopt-ls | wingopt | `daily_assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 3 |
| cpsat | Google | `daily_assignment/cpsat` | cpsat | 既定 | △実行可能(最適と未証明) 3 |
| glop | Google | `daily_assignment/ortools` | glop | 既定 | —非対応 3 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| pdlp | Google | `daily_assignment/ortools` | pdlp | 既定 | —非対応 3 |
| clp | COIN-OR | `daily_assignment/ortools` | clp | 既定 | —非対応 3 |
| wingopt-cp-no-fairness | wingopt | `daily_assignment/wingopt` | wingopt.cp | 既定 | △実行可能(最適と未証明) 3 |
| wingopt-ls-no-fairness | wingopt | `daily_assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 3 |
| wingopt-cp-strict | wingopt | `daily_assignment/wingopt` | wingopt.cp | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | △実行可能(最適と未証明) 3 |
| wingopt-ls-strict | wingopt | `daily_assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000, 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | △実行可能(最適と未証明) 3 |
| cpsat-strict | Google | `daily_assignment/cpsat` | cpsat | 制約=coverage+unavailable+max_consecutive_work+min_rest_days+forbidden_pair+rest_interval | △実行可能(最適と未証明) 3 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](shift_scheduling_solvers/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](shift_scheduling_solvers/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](shift_scheduling_solvers/scaling.svg)

---

## 詳細:反復回数

![反復回数](shift_scheduling_solvers/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](shift_scheduling_solvers/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 10x30 |
| --- | ---: |
| wingopt-no-fairness | ✓ 4.39 ms(3/3) |
| glpk-no-fairness | ✓ 8.10 ms(3/3) |
| glpk | ✓ 0.011 s(3/3) |
| highs-no-fairness | ✓ 0.022 s(3/3) |
| glpk-strict | ✓ 0.026 s(3/3) |
| cbc-no-fairness | ✓ 0.035 s(3/3) |
| scip-no-fairness | ✓ 0.039 s(3/3) |
| wingopt-pseudocost | ✓ 0.056 s(3/3) |
| wingopt | ✓ 0.061 s(3/3) |
| wingopt-most-fractional | ✓ 0.062 s(3/3) |
| highs | ✓ 0.065 s(3/3) |
| scip | ✓ 0.082 s(3/3) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 10x30 |
| --- | ---: |
| cbc | ✓ 0.100 s(3/3) |
| wingopt-strict | ✓ 0.107 s(3/3) |
| highs-strict | ✓ 0.154 s(3/3) |
| scip-strict | ✓ 0.254 s(3/3) |
| cbc-strict | ✓ 0.275 s(3/3) |
| cpsat-no-fairness | △ 0.200 s(2/3) |
| wingopt-lp | —非対応 |
| wingopt-cp | △実行可能(最適と未証明) |
| wingopt-cp-norestarts | △実行可能(最適と未証明) |
| wingopt-ls | △実行可能(最適と未証明) |
| cpsat | △実行可能(最適と未証明) |
| glop | —非対応 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 10x30 |
| --- | ---: |
| pdlp | —非対応 |
| clp | —非対応 |
| wingopt-cp-no-fairness | △実行可能(最適と未証明) |
| wingopt-ls-no-fairness | △実行可能(最適と未証明) |
| wingopt-cp-strict | △実行可能(最適と未証明) |
| wingopt-ls-strict | △実行可能(最適と未証明) |
| cpsat-strict | △実行可能(最適と未証明) |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | shift_scheduling |
| 時間制限 | 30.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1, 2(繰り返し 1 回) |
| インスタンス | 10x30 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-04T15:56:28+00:00 〜 2026-11-05T10:32:16+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 235a6fed1d32cdcbd5ae4f6214e6b63737be6e00(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `46c649766a82a69297655cc6a964667966641b4b`・wingopt `235a6fed1d32cdcbd5ae4f6214e6b63737be6e00(release)` |
