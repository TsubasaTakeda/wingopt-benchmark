---
marp: true
paginate: true
title: "job_shop_cp"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# job_shop_cp

ジョブショップ(makespan の最小化)で、wingopt の CP・局所探索と CP-SAT・MIP のソルバーを大きさごとに比べる

## 結論

- 最も良い方式は cpsat(解けた数 6/6、時間の幾何平均 0.066 s)。
- wingopt で最も良いのは wingopt-cp(解けた数 6/6、シフト付きの時間で cpsat の 1.7 倍)。
- 最も大きい 10x10 で最速は wingopt-cp-noprecedence(0.037 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cpsat | 6/6 | 0.066 s | 0.105 s | - |
| 2 | cpsat-mip | 6/6 | 0.109 s | 0.156 s | - |
| 3 | wingopt-cp | 6/6 | 0.089 s | 0.182 s | 1,204,504 |
| 4 | wingopt-cp-lns-random | 6/6 | 0.077 s | 0.206 s | 1,719,894 |
| 5 | wingopt-cp-linear | 6/6 | 0.082 s | 0.229 s | 3,185,043 |
| 6 | wingopt-cp-nolns | 6/6 | 0.099 s | 0.230 s | 1,920,371 |
| 7 | wingopt-cp-luby | 6/6 | 0.095 s | 0.235 s | 1,437,028 |
| 8 | wingopt-cp-norestarts | 6/6 | 0.111 s | 0.245 s | 2,020,406 |
| 9 | wingopt-cp-geometric | 6/6 | 0.098 s | 0.248 s | 2,263,672 |
| 10 | wingopt-cp-pairwise | 6/6 | 0.096 s | 0.351 s | 4,053,432 |
| 11 | wingopt-cp-first-fail | 6/6 | 0.161 s | 0.413 s | 3,525,307 |
| 12 | wingopt-cp-input-order | 6/6 | 0.166 s | 0.429 s | 3,188,052 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | highs | 6/6 | 1.554 s | 3.228 s | 50,941 |
| 14 | scip | 6/6 | 2.544 s | 5.622 s | 180,852 |
| 15 | wingopt-mip-nofixpropagate | 4/6 | 0.876 s | 11.1 s | 51,543 |
| 16 | wingopt-mip | 4/6 | 0.878 s | 11.2 s | 55,501 |
| 17 | glpk | 4/6 | 0.780 s | 12.7 s | 55,683 |
| 18 | wingopt-cp-noprecedence | 4/6 | 0.414 s | 14.3 s | 22,516,423 |
| 19 | cbc | 4/6 | 2.302 s | 15.8 s | 164,932 |
| 20 | wingopt-ls | 0/6 | - | 60.0 s | - |
| 21 | wingopt-ls-noweighting | 0/6 | - | 60.0 s | - |
| 22 | wingopt-ls-linear | 0/6 | - | 60.0 s | - |
| 23 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 24 | glop | 0/6 | - | 60.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | pdlp | 0/6 | - | 60.0 s | - |
| 26 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

いくつかの仕事が、仕事ごとに決まった順で機械を回ります。1 台の機械は同時に 1 つの作業しかできません。最後の作業が終わる時刻(makespan)を最小にします。機械ごとの「重ならない」(no_overlap)の伝播の強さが、CP の速さを大きく左右します。(解説:[job_shop.md](../problems/job_shop.md))

![解の例](job_shop_cp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cpsat | Google | `interval/cpsat` | cpsat | 既定 | ✓最適 6 |
| cpsat-mip | Google | `disjunctive/cpsat` | cpsat | 既定 | ✓最適 6 |
| wingopt-cp | wingopt | `interval/wingopt` | wingopt.cp | 既定 | ✓最適 6 |
| wingopt-cp-lns-random | wingopt | `interval/wingopt` | wingopt.cp | cp.lns=random | ✓最適 6 |
| wingopt-cp-linear | wingopt | `disjunctive/wingopt` | wingopt.cp | 既定 | ✓最適 6 |
| wingopt-cp-nolns | wingopt | `interval/wingopt` | wingopt.cp | cp.lns=off | ✓最適 6 |
| wingopt-cp-luby | wingopt | `interval/wingopt` | wingopt.cp | cp.restart_interval=luby | ✓最適 6 |
| wingopt-cp-norestarts | wingopt | `interval/wingopt` | wingopt.cp | cp.restarts=False | ✓最適 6 |
| wingopt-cp-geometric | wingopt | `interval/wingopt` | wingopt.cp | cp.restart_interval=geometric | ✓最適 6 |
| wingopt-cp-pairwise | wingopt | `interval/wingopt` | wingopt.cp | cp.no_overlap=pairwise | ✓最適 6 |
| wingopt-cp-first-fail | wingopt | `interval/wingopt` | wingopt.cp | cp.variable_selection=first_fail | ✓最適 6 |
| wingopt-cp-input-order | wingopt | `interval/wingopt` | wingopt.cp | cp.variable_selection=input_order | ✓最適 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs | HiGHS | `disjunctive/highspy` | highs | 既定 | ✓最適 6 |
| scip | SCIP | `disjunctive/pyscipopt` | scip | 既定 | ✓最適 6 |
| wingopt-mip-nofixpropagate | wingopt | `disjunctive/wingopt` | wingopt.mip | mip.fix_propagate=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-mip | wingopt | `disjunctive/wingopt` | wingopt.mip | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| glpk | GLPK | `disjunctive/glpk` | glpk | 既定 | ✓最適 4 ✗解なし(時間切れ) 1 △実行可能(最適と未証明) 1 |
| wingopt-cp-noprecedence | wingopt | `interval/wingopt` | wingopt.cp | cp.precedence_branching=False | ✓最適 4 △実行可能(最適と未証明) 2 |
| cbc | COIN-OR | `disjunctive/pulp` | cbc | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-ls | wingopt | `interval/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 6 |
| wingopt-ls-noweighting | wingopt | `interval/wingopt` | wingopt.ls | ls.iterations=1000000000000, ls.weighting=False | △実行可能(最適と未証明) 6 |
| wingopt-ls-linear | wingopt | `disjunctive/wingopt` | wingopt.ls | ls.iterations=1000000000000 | △実行可能(最適と未証明) 6 |
| wingopt-lp | wingopt | `disjunctive/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| glop | Google | `disjunctive/ortools` | glop | 既定 | —非対応 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| pdlp | Google | `disjunctive/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `disjunctive/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](job_shop_cp/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](job_shop_cp/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](job_shop_cp/scaling.svg)

---

## 詳細:反復回数

![反復回数](job_shop_cp/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](job_shop_cp/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 6x6 | 8x8 | 10x10 |
| --- | ---: | ---: | ---: |
| cpsat | ✓ 0.019 s(2/2) | ✓ 0.107 s(2/2) | ✓ 0.142 s(2/2) |
| cpsat-mip | ✓ 0.038 s(2/2) | ✓ 0.104 s(2/2) | ✓ 0.323 s(2/2) |
| wingopt-cp | ✓ 0.015 s(2/2) | ✓ 0.117 s(2/2) | ✓ 0.414 s(2/2) |
| wingopt-cp-lns-random | ✓ 0.012 s(2/2) | ✓ 0.076 s(2/2) | ✓ 0.523 s(2/2) |
| wingopt-cp-linear | ✓ 0.011 s(2/2) | ✓ 0.097 s(2/2) | ✓ 0.520 s(2/2) |
| wingopt-cp-nolns | ✓ 0.016 s(2/2) | ✓ 0.103 s(2/2) | ✓ 0.574 s(2/2) |
| wingopt-cp-luby | ✓ 0.016 s(2/2) | ✓ 0.088 s(2/2) | ✓ 0.610 s(2/2) |
| wingopt-cp-norestarts | ✓ 0.016 s(2/2) | ✓ 0.145 s(2/2) | ✓ 0.580 s(2/2) |
| wingopt-cp-geometric | ✓ 0.019 s(2/2) | ✓ 0.081 s(2/2) | ✓ 0.612 s(2/2) |
| wingopt-cp-pairwise | ✓ 0.012 s(2/2) | ✓ 0.098 s(2/2) | ✓ 0.732 s(2/2) |
| wingopt-cp-first-fail | ✓ 0.017 s(2/2) | ✓ 0.331 s(2/2) | ✓ 0.758 s(2/2) |
| wingopt-cp-input-order | ✓ 0.018 s(2/2) | ✓ 0.245 s(2/2) | ✓ 1.023 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 6x6 | 8x8 | 10x10 |
| --- | ---: | ---: | ---: |
| highs | ✓ 0.367 s(2/2) | ✓ 1.042 s(2/2) | ✓ 9.816 s(2/2) |
| scip | ✓ 0.426 s(2/2) | ✓ 2.034 s(2/2) | ✓ 19.0 s(2/2) |
| wingopt-mip-nofixpropagate | ✓ 0.254 s(2/2) | ✓ 3.023 s(2/2) | △実行可能(最適と未証明) |
| wingopt-mip | ✓ 0.235 s(2/2) | ✓ 3.275 s(2/2) | △実行可能(最適と未証明) |
| glpk | ✓ 0.099 s(2/2) | ✓ 6.128 s(2/2) | △実行可能(最適と未証明) ✗解なし(時間切れ) |
| wingopt-cp-noprecedence | ✓ 0.352 s(2/2) | △ 6.462 s(1/2) | △ 0.037 s(1/2) |
| cbc | ✓ 0.511 s(2/2) | ✓ 10.4 s(2/2) | △実行可能(最適と未証明) |
| wingopt-ls | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-ls-noweighting | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-ls-linear | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| glop | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 6x6 | 8x8 | 10x10 |
| --- | ---: | ---: | ---: |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | job_shop |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 6x6・8x8・10x10 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-10T19:29:05+00:00 〜 2026-11-10T20:06:27+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
