---
marp: true
paginate: true
title: "rcpsp_cp"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# rcpsp_cp

RCPSP(makespan の最小化)で、wingopt の CP・局所探索と CP-SAT・MIP のソルバーを大きさごとに比べる

## 結論

- 最も良い方式は wingopt-cp-norestarts(解けた数 6/6、時間の幾何平均 1.56 ms)。
- wingopt の wingopt-cp-norestarts が最も良い方式。
- 最も大きい j120 で最速は wingopt-cp-geometric(2.46 ms)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-cp-norestarts | 6/6 | 1.56 ms | 2.06 ms | 5,100 |
| 2 | wingopt-cp-geometric | 6/6 | 1.49 ms | 2.40 ms | 11,025 |
| 3 | wingopt-cp-lns-random | 6/6 | 1.60 ms | 2.46 ms | 10,374 |
| 4 | wingopt-cp-luby | 6/6 | 1.59 ms | 2.51 ms | 9,969 |
| 5 | wingopt-cp | 6/6 | 1.60 ms | 2.59 ms | 12,019 |
| 6 | wingopt-cp-nolns | 6/6 | 1.91 ms | 3.59 ms | 9,773 |
| 7 | wingopt-cp-first-fail | 6/6 | 2.56 ms | 6.15 ms | 41,250 |
| 8 | cpsat | 6/6 | 0.029 s | 0.032 s | - |
| 9 | wingopt-cp-input-order | 6/6 | 0.012 s | 1.723 s | 19,138,618 |
| 10 | cpsat-mip | 6/6 | 3.707 s | 5.087 s | - |
| 11 | highs | 4/6 | 7.083 s | 18.7 s | 12,478 |
| 12 | wingopt-mip-harris | 4/6 | 8.390 s | 19.7 s | 18,340 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | scip | 4/6 | 14.9 s | 27.1 s | 37,268 |
| 14 | wingopt-mip-nodiving | 3/6 | 5.427 s | 27.3 s | 45,180 |
| 15 | wingopt-mip-nodivebacktracking | 3/6 | 10.4 s | 29.8 s | 47,095 |
| 16 | wingopt-mip-pseudocost | 3/6 | 9.172 s | 30.1 s | 9,325 |
| 17 | wingopt-mip | 3/6 | 11.0 s | 30.4 s | 48,572 |
| 18 | wingopt-mip-nofixpropagate | 2/6 | 9.077 s | 35.8 s | 43,152 |
| 19 | cbc | 1/6 | 1.901 s | 42.1 s | 1,794 |
| 20 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 21 | wingopt-ls-noweighting | 0/6 | - | 60.0 s | - |
| 22 | wingopt-mip-noperturbation | 0/6 | - | 60.0 s | - |
| 23 | wingopt-cp-linear | 0/6 | - | 60.0 s | - |
| 24 | wingopt-ls-linear | 0/6 | - | 60.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 26 | glpk | 0/6 | - | 60.0 s | - |
| 27 | glop | 0/6 | - | 60.0 s | - |
| 28 | pdlp | 0/6 | - | 60.0 s | - |
| 29 | clp | 0/6 | - | 60.0 s | - |
| 30 | wingopt-mip-noexactlyone | 0/6 | - | 60.0 s | - |

---


## 問題

作業の前後関係と、作業が使う資源(人・機械・予算など)の容量を守って予定を組み、最後の作業が終わる時刻(makespan)を最小にする問題です。資源ごとの「同時に使う量の合計が容量以下」(cumulative)の伝播の強さが、CP の速さを左右します。(解説:[rcpsp.md](../problems/rcpsp.md))

![解の例](rcpsp_cp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-cp-norestarts | wingopt | `interval/wingopt` | wingopt.cp | cp.restarts=False | ✓最適 6 |
| wingopt-cp-geometric | wingopt | `interval/wingopt` | wingopt.cp | cp.restart_interval=geometric | ✓最適 6 |
| wingopt-cp-lns-random | wingopt | `interval/wingopt` | wingopt.cp | cp.lns=random | ✓最適 6 |
| wingopt-cp-luby | wingopt | `interval/wingopt` | wingopt.cp | cp.restart_interval=luby | ✓最適 6 |
| wingopt-cp | wingopt | `interval/wingopt` | wingopt.cp | 既定 | ✓最適 6 |
| wingopt-cp-nolns | wingopt | `interval/wingopt` | wingopt.cp | cp.lns=off | ✓最適 6 |
| wingopt-cp-first-fail | wingopt | `interval/wingopt` | wingopt.cp | cp.variable_selection=first_fail | ✓最適 6 |
| cpsat | Google | `interval/cpsat` | cpsat | 既定 | ✓最適 6 |
| wingopt-cp-input-order | wingopt | `interval/wingopt` | wingopt.cp | cp.variable_selection=input_order | ✓最適 6 |
| cpsat-mip | Google | `time_indexed/cpsat` | cpsat | 既定 | ✓最適 6 |
| highs | HiGHS | `time_indexed/highspy` | highs | 既定 | ✓最適 4 ✗解なし(時間切れ) 2 |
| wingopt-mip-harris | wingopt | `time_indexed/wingopt` | wingopt.mip | lp.simplex.dual_ratio=harris | ✓最適 4 △実行可能(最適と未証明) 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| scip | SCIP | `time_indexed/pyscipopt` | scip | 既定 | ✓最適 4 ✗解なし(時間切れ) 2 |
| wingopt-mip-nodiving | wingopt | `time_indexed/wingopt` | wingopt.mip | mip.diving=False | ✓最適 3 △実行可能(最適と未証明) 3 |
| wingopt-mip-nodivebacktracking | wingopt | `time_indexed/wingopt` | wingopt.mip | mip.dive_backtracking=False | ✓最適 3 △実行可能(最適と未証明) 3 |
| wingopt-mip-pseudocost | wingopt | `time_indexed/wingopt` | wingopt.mip | mip.branching=pseudocost | △実行可能(最適と未証明) 3 ✓最適 3 |
| wingopt-mip | wingopt | `time_indexed/wingopt` | wingopt.mip | 既定 | ✓最適 3 △実行可能(最適と未証明) 3 |
| wingopt-mip-nofixpropagate | wingopt | `time_indexed/wingopt` | wingopt.mip | mip.fix_propagate=False | △実行可能(最適と未証明) 3 ✓最適 2 ✗解なし(時間切れ) 1 |
| cbc | COIN-OR | `time_indexed/pulp` | cbc | 既定 | ✗解なし(時間切れ) 5 ✓最適 1 |
| wingopt-ls | wingopt | `interval/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 5 ✗解なし(時間切れ) 1 |
| wingopt-ls-noweighting | wingopt | `interval/wingopt` | wingopt.ls | ls.iterations=1000000000000, ls.weighting=False | ✗解なし(時間切れ) 4 △実行可能(最適と未証明) 2 |
| wingopt-mip-noperturbation | wingopt | `time_indexed/wingopt` | wingopt.mip | lp.simplex.dual_perturbation=False | ✗解なし(時間切れ) 4 △実行可能(最適と未証明) 2 |
| wingopt-cp-linear | wingopt | `time_indexed/wingopt` | wingopt.cp | 既定 | ✗解なし(時間切れ) 6 |
| wingopt-ls-linear | wingopt | `time_indexed/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 3 ✗解なし(時間切れ) 3 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-lp | wingopt | `time_indexed/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| glpk | GLPK | `time_indexed/glpk` | glpk | 既定 | ✗解なし(時間切れ) 6 |
| glop | Google | `time_indexed/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `time_indexed/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `time_indexed/ortools` | clp | 既定 | —非対応 6 |
| wingopt-mip-noexactlyone | wingopt | `time_indexed/wingopt` | wingopt.mip | mip.exactly_one=False | △実行可能(最適と未証明) 3 ✗解なし(時間切れ) 3 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](rcpsp_cp/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](rcpsp_cp/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](rcpsp_cp/scaling.svg)

---

## 詳細:反復回数

![反復回数](rcpsp_cp/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | j30 | j60 | j120 |
| --- | ---: | ---: | ---: |
| wingopt-cp-norestarts | ✓ 1.01 ms(2/2) | ✓ 1.15 ms(2/2) | ✓ 3.27 ms(2/2) |
| wingopt-cp-geometric | ✓ 1.54 ms(2/2) | ✓ 0.88 ms(2/2) | ✓ 2.46 ms(2/2) |
| wingopt-cp-lns-random | ✓ 1.57 ms(2/2) | ✓ 0.89 ms(2/2) | ✓ 2.95 ms(2/2) |
| wingopt-cp-luby | ✓ 1.75 ms(2/2) | ✓ 0.86 ms(2/2) | ✓ 2.67 ms(2/2) |
| wingopt-cp | ✓ 1.91 ms(2/2) | ✓ 0.86 ms(2/2) | ✓ 2.48 ms(2/2) |
| wingopt-cp-nolns | ✓ 2.03 ms(2/2) | ✓ 1.22 ms(2/2) | ✓ 2.79 ms(2/2) |
| wingopt-cp-first-fail | ✓ 4.07 ms(2/2) | ✓ 1.47 ms(2/2) | ✓ 2.80 ms(2/2) |
| cpsat | ✓ 0.021 s(2/2) | ✓ 0.027 s(2/2) | ✓ 0.045 s(2/2) |
| wingopt-cp-input-order | ✓ 0.108 s(2/2) | ✓ 3.71 ms(2/2) | ✓ 3.82 ms(2/2) |
| cpsat-mip | ✓ 1.260 s(2/2) | ✓ 3.975 s(2/2) | ✓ 10.2 s(2/2) |
| highs | ✓ 4.162 s(2/2) | ✓ 12.1 s(2/2) | ✗解なし(時間切れ) |
| wingopt-mip-harris | △ 4.094 s(1/2) | △ 14.4 s(1/2) | ✓ 9.180 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | j30 | j60 | j120 |
| --- | ---: | ---: | ---: |
| scip | ✓ 8.726 s(2/2) | ✓ 25.4 s(2/2) | ✗解なし(時間切れ) |
| wingopt-mip-nodiving | △ 4.947 s(1/2) | △ 38.1 s(1/2) | △ 0.849 s(1/2) |
| wingopt-mip-nodivebacktracking | △ 5.047 s(1/2) | △ 39.2 s(1/2) | △ 5.710 s(1/2) |
| wingopt-mip-pseudocost | △実行可能(最適と未証明) | △ 2.879 s(1/2) | ✓ 16.4 s(2/2) |
| wingopt-mip | △ 5.769 s(1/2) | △ 41.8 s(1/2) | △ 5.559 s(1/2) |
| wingopt-mip-nofixpropagate | △ 14.7 s(1/2) | △実行可能(最適と未証明) ✗解なし(時間切れ) | △ 5.614 s(1/2) |
| cbc | △ 1.901 s(1/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) ✗解なし(時間切れ) |
| wingopt-ls-noweighting | △実行可能(最適と未証明) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-mip-noperturbation | △実行可能(最適と未証明) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-cp-linear | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-ls-linear | △実行可能(最適と未証明) | △実行可能(最適と未証明) ✗解なし(時間切れ) | ✗解なし(時間切れ) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | j30 | j60 | j120 |
| --- | ---: | ---: | ---: |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| glpk | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |
| wingopt-mip-noexactlyone | △実行可能(最適と未証明) | ✗解なし(時間切れ) | △実行可能(最適と未証明) ✗解なし(時間切れ) |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | rcpsp |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | j30・j60・j120 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-10T20:07:33+00:00 〜 2026-11-10T21:33:08+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
