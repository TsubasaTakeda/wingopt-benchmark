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

- 最も良い方式は glpk(解けた数 2/2、時間の幾何平均 1.44 ms)。
- wingopt で最も良いのは wingopt-most-fractional(解けた数 2/2、シフト付きの時間で glpk の 1.5 倍)。
- 最も大きい 6x7 で最速は glpk(2.20 ms)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glpk | 2/2 | 1.44 ms | 1.57 ms | 76 |
| 2 | wingopt-most-fractional | 2/2 | 2.12 ms | 2.36 ms | 128 |
| 3 | wingopt-pseudocost | 2/2 | 2.45 ms | 2.64 ms | 128 |
| 4 | wingopt | 2/2 | 3.42 ms | 3.92 ms | 150 |
| 5 | scip | 2/2 | 7.69 ms | 8.52 ms | 19 |
| 6 | cpsat | 2/2 | 0.014 s | 0.017 s | - |
| 7 | cbc | 2/2 | 0.017 s | 0.018 s | 0 |
| 8 | highs | 2/2 | 0.018 s | 0.018 s | 26 |
| 9 | wingopt-cp-norestarts | 2/2 | 0.306 s | 1.164 s | 6,311,800 |
| 10 | wingopt-cp | 1/2 | 0.062 s | 4.186 s | 319,663 |
| 11 | wingopt-lp | 0/2 | - | 10.000 s | - |
| 12 | wingopt-ls | 0/2 | - | 10.000 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | glop | 0/2 | - | 10.000 s | - |
| 14 | pdlp | 0/2 | - | 10.000 s | - |
| 15 | clp | 0/2 | - | 10.000 s | - |

---


## 問題

対象期間の日ごとに、メンバーをシフト種別(または「休み」)にちょうど 1 つ割り当てて、役職ごとの必要人数を満たしながら、人件費や希望の反映度といった目的を最適化する問題です。割当の等式はどの問題でも同じ形ですが、連勤の上限・休息間隔・NG ペア・公平性など、現場でよく効く制約・目的項の**候補が多く、どれを有効にするかを実行時(YAML の `variants`)で選ぶ**点がこの問題の特徴です。定式化そのものは一般化割当問題に近い単純な 0-1 の等式・不等式なので、候補が増えたときに探索の速さがどれだけ落ちるかを見るのに向いています。(解説:[shift_scheduling.md](../problems/shift_scheduling.md))

![解の例](shift_scheduling_smoke/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `daily_assignment/glpk` | glpk | 既定 | ✓最適 2 |
| wingopt-most-fractional | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=most_fractional | ✓最適 2 |
| wingopt-pseudocost | wingopt | `daily_assignment/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 2 |
| wingopt | wingopt | `daily_assignment/wingopt` | wingopt.mip | 既定 | ✓最適 2 |
| scip | SCIP | `daily_assignment/pyscipopt` | scip | 既定 | ✓最適 2 |
| cpsat | Google | `daily_assignment/cpsat` | cpsat | 既定 | ✓最適 2 |
| cbc | COIN-OR | `daily_assignment/pulp` | cbc | 既定 | ✓最適 2 |
| highs | HiGHS | `daily_assignment/highspy` | highs | 既定 | ✓最適 2 |
| wingopt-cp-norestarts | wingopt | `daily_assignment/wingopt` | wingopt.cp | cp.restarts=False | ✓最適 2 |
| wingopt-cp | wingopt | `daily_assignment/wingopt` | wingopt.cp | 既定 | ✓最適 1 △実行可能(最適と未証明) 1 |
| wingopt-lp | wingopt | `daily_assignment/wingopt` | wingopt.lp | 既定 | —非対応 2 |
| wingopt-ls | wingopt | `daily_assignment/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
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
| glpk | ✓ 0.94 ms(1/1) | ✓ 2.20 ms(1/1) |
| wingopt-most-fractional | ✓ 1.32 ms(1/1) | ✓ 3.40 ms(1/1) |
| wingopt-pseudocost | ✓ 1.66 ms(1/1) | ✓ 3.62 ms(1/1) |
| wingopt | ✓ 2.01 ms(1/1) | ✓ 5.82 ms(1/1) |
| scip | ✓ 4.85 ms(1/1) | ✓ 0.012 s(1/1) |
| cpsat | ✓ 7.39 ms(1/1) | ✓ 0.026 s(1/1) |
| cbc | ✓ 0.014 s(1/1) | ✓ 0.021 s(1/1) |
| highs | ✓ 0.018 s(1/1) | ✓ 0.019 s(1/1) |
| wingopt-cp-norestarts | ✓ 0.039 s(1/1) | ✓ 2.417 s(1/1) |
| wingopt-cp | ✓ 0.062 s(1/1) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 4x7 | 6x7 |
| --- | ---: | ---: |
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
| 実行した期間 | 2026-11-04T15:23:26+00:00 〜 2026-11-04T15:26:07+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 235a6fed1d32cdcbd5ae4f6214e6b63737be6e00(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `46c649766a82a69297655cc6a964667966641b4b`・wingopt `235a6fed1d32cdcbd5ae4f6214e6b63737be6e00(release)` |
