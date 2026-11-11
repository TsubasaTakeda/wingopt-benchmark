---
marp: true
paginate: true
title: "n_queens_cp"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# n_queens_cp

n クイーン問題(置き方を 1 つ見つける(費用 0)と、費用付きで最適な置き方を探すもの)で、wingopt の CP・局所探索と CP-SAT・MIP のソルバーを大きさごとに比べる

## 結論

- 最も良い方式は highs(解けた数 8/8、時間の幾何平均 0.202 s)。
- wingopt で最も良いのは wingopt-cp(解けた数 8/8、シフト付きの時間で highs の 1.6 倍)。
- 最も大きい cost-n16 で最速は wingopt-mip-pseudocost(0.056 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | highs | 8/8 | 0.202 s | 0.646 s | 2,059 |
| 2 | wingopt-cp | 8/8 | 0.046 s | 1.066 s | 4,200,639 |
| 3 | wingopt-cp-middle | 8/8 | 0.019 s | 1.070 s | 4,118,109 |
| 4 | wingopt-mip-nodiving | 8/8 | 0.119 s | 1.162 s | 10,938 |
| 5 | wingopt-cp-lns-random | 8/8 | 0.042 s | 1.229 s | 5,079,099 |
| 6 | wingopt-mip-pseudocost | 8/8 | 0.079 s | 1.260 s | 5,901 |
| 7 | wingopt-cp-nolns | 8/8 | 0.047 s | 1.264 s | 5,750,332 |
| 8 | wingopt-mip-noperturbation | 8/8 | 0.127 s | 1.335 s | 7,884 |
| 9 | wingopt-mip | 8/8 | 0.123 s | 1.340 s | 7,884 |
| 10 | cpsat-mip | 8/8 | 0.272 s | 1.377 s | - |
| 11 | wingopt-cp-luby | 8/8 | 0.065 s | 2.552 s | 13,306,984 |
| 12 | wingopt-cp-hall | 8/8 | 0.214 s | 3.243 s | 7,294,679 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | cpsat | 8/8 | 0.477 s | 3.349 s | - |
| 14 | wingopt-ls-linear | 6/8 | 0.033 s | 6.501 s | 2,044 |
| 15 | glpk | 6/8 | 0.056 s | 6.777 s | 1,454 |
| 16 | wingopt-ls | 6/8 | 0.077 s | 6.803 s | 302 |
| 17 | cbc | 6/8 | 0.243 s | 7.204 s | 3,064 |
| 18 | scip | 6/8 | 0.254 s | 7.264 s | 6,382 |
| 19 | wingopt-cp-geometric | 6/8 | 0.025 s | 7.853 s | 5,033,042 |
| 20 | wingopt-cp-linear | 6/8 | 0.082 s | 8.332 s | 5,845,018 |
| 21 | wingopt-ls-noweighting | 4/8 | 0.115 s | 17.3 s | 424 |
| 22 | wingopt-cp-norestarts | 4/8 | 0.024 s | 18.3 s | 5,637,044 |
| 23 | wingopt-cp-first-fail | 4/8 | 0.047 s | 20.8 s | 15,426,768 |
| 24 | wingopt-cp-input-order | 4/8 | 0.049 s | 20.9 s | 16,302,598 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | wingopt-lp | 0/8 | - | 60.0 s | - |
| 26 | glop | 0/8 | - | 60.0 s | - |
| 27 | pdlp | 0/8 | - | 60.0 s | - |
| 28 | clp | 0/8 | - | 60.0 s | - |

---


## 問題

n × n の盤に n 個のクイーンを、どの 2 つも同じ行・同じ列・同じ斜めに並ばないように置く問題です。マスごとに置く費用を付けると、置き方の中で費用の合計が最小のものを探す問題になります。制約は全て「値が全て違う」(all_different)で書けるので、CP の伝播と変数の選び方、局所探索の規模の伸びがよく見えます。(解説:[n_queens.md](../problems/n_queens.md))

![解の例](n_queens_cp/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs | HiGHS | `binary/highspy` | highs | 既定 | ✓最適 8 |
| wingopt-cp | wingopt | `column/wingopt` | wingopt.cp | 既定 | ✓最適 8 |
| wingopt-cp-middle | wingopt | `column/wingopt` | wingopt.cp | cp.value_selection=middle | ✓最適 8 |
| wingopt-mip-nodiving | wingopt | `binary/wingopt` | wingopt.mip | mip.diving=False | ✓最適 8 |
| wingopt-cp-lns-random | wingopt | `column/wingopt` | wingopt.cp | cp.lns=random | ✓最適 8 |
| wingopt-mip-pseudocost | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=pseudocost | ✓最適 8 |
| wingopt-cp-nolns | wingopt | `column/wingopt` | wingopt.cp | cp.lns=off | ✓最適 8 |
| wingopt-mip-noperturbation | wingopt | `binary/wingopt` | wingopt.mip | lp.simplex.dual_perturbation=False | ✓最適 8 |
| wingopt-mip | wingopt | `binary/wingopt` | wingopt.mip | 既定 | ✓最適 8 |
| cpsat-mip | Google | `binary/cpsat` | cpsat | 既定 | ✓最適 8 |
| wingopt-cp-luby | wingopt | `column/wingopt` | wingopt.cp | cp.restart_interval=luby | ✓最適 8 |
| wingopt-cp-hall | wingopt | `column/wingopt` | wingopt.cp | cp.all_different=hall_intervals | ✓最適 8 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cpsat | Google | `column/cpsat` | cpsat | 既定 | ✓最適 8 |
| wingopt-ls-linear | wingopt | `binary/wingopt` | wingopt.ls | ls.iterations=1000000000000 | ✓最適 6 △実行可能(最適と未証明) 2 |
| glpk | GLPK | `binary/glpk` | glpk | 既定 | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt-ls | wingopt | `column/wingopt` | wingopt.ls | ls.iterations=1000000000000 | ✓最適 6 △実行可能(最適と未証明) 2 |
| cbc | COIN-OR | `binary/pulp` | cbc | 既定 | ✓最適 6 ✗解なし(時間切れ) 2 |
| scip | SCIP | `binary/pyscipopt` | scip | 既定 | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt-cp-geometric | wingopt | `column/wingopt` | wingopt.cp | cp.restart_interval=geometric | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt-cp-linear | wingopt | `binary/wingopt` | wingopt.cp | 既定 | ✓最適 6 ✗解なし(時間切れ) 2 |
| wingopt-ls-noweighting | wingopt | `column/wingopt` | wingopt.ls | ls.iterations=1000000000000, ls.weighting=False | ✓最適 4 ✗解なし(時間切れ) 2 △実行可能(最適と未証明) 2 |
| wingopt-cp-norestarts | wingopt | `column/wingopt` | wingopt.cp | cp.restarts=False | ✓最適 4 ✗解なし(時間切れ) 4 |
| wingopt-cp-first-fail | wingopt | `column/wingopt` | wingopt.cp | cp.variable_selection=first_fail | ✓最適 4 ✗解なし(時間切れ) 4 |
| wingopt-cp-input-order | wingopt | `column/wingopt` | wingopt.cp | cp.variable_selection=input_order | ✓最適 4 ✗解なし(時間切れ) 4 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-lp | wingopt | `binary/wingopt` | wingopt.lp | 既定 | —非対応 8 |
| glop | Google | `binary/ortools` | glop | 既定 | —非対応 8 |
| pdlp | Google | `binary/ortools` | pdlp | 既定 | —非対応 8 |
| clp | COIN-OR | `binary/ortools` | clp | 既定 | —非対応 8 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](n_queens_cp/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](n_queens_cp/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](n_queens_cp/scaling.svg)

---

## 詳細:反復回数

![反復回数](n_queens_cp/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](n_queens_cp/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | n8 | n50 | n200 | cost-n16 |
| --- | ---: | ---: | ---: | ---: |
| highs | ✓ 0.014 s(2/2) | ✓ 0.081 s(2/2) | ✓ 1.126 s(2/2) | ✓ 1.283 s(2/2) |
| wingopt-cp | ✓ 0.20 ms(2/2) | ✓ 0.013 s(2/2) | ✓ 0.376 s(2/2) | ✓ 4.266 s(2/2) |
| wingopt-cp-middle | ✓ 0.14 ms(2/2) | ✓ 3.19 ms(2/2) | ✓ 0.072 s(2/2) | ✓ 4.248 s(2/2) |
| wingopt-mip-nodiving | ✓ 0.64 ms(2/2) | ✓ 0.088 s(2/2) | ✓ 4.065 s(2/2) | ✓ 0.876 s(2/2) |
| wingopt-cp-lns-random | ✓ 0.19 ms(2/2) | ✓ 0.013 s(2/2) | ✓ 0.229 s(2/2) | ✓ 5.500 s(2/2) |
| wingopt-mip-pseudocost | ✓ 0.96 ms(2/2) | ✓ 0.142 s(2/2) | ✓ 5.763 s(2/2) | ✓ 0.049 s(2/2) |
| wingopt-cp-nolns | ✓ 0.22 ms(2/2) | ✓ 0.016 s(2/2) | ✓ 0.251 s(2/2) | ✓ 5.525 s(2/2) |
| wingopt-mip-noperturbation | ✓ 0.98 ms(2/2) | ✓ 0.172 s(2/2) | ✓ 5.770 s(2/2) | ✓ 0.265 s(2/2) |
| wingopt-mip | ✓ 0.96 ms(2/2) | ✓ 0.156 s(2/2) | ✓ 5.828 s(2/2) | ✓ 0.262 s(2/2) |
| cpsat-mip | ✓ 6.81 ms(2/2) | ✓ 0.158 s(2/2) | ✓ 4.077 s(2/2) | ✓ 1.243 s(2/2) |
| wingopt-cp-luby | ✓ 0.21 ms(2/2) | ✓ 0.026 s(2/2) | ✓ 0.233 s(2/2) | ✓ 13.8 s(2/2) |
| wingopt-cp-hall | ✓ 0.38 ms(2/2) | ✓ 0.135 s(2/2) | ✓ 3.101 s(2/2) | ✓ 13.0 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | n8 | n50 | n200 | cost-n16 |
| --- | ---: | ---: | ---: | ---: |
| cpsat | ✓ 6.32 ms(2/2) | ✓ 0.201 s(2/2) | ✓ 14.1 s(2/2) | ✓ 2.882 s(2/2) |
| wingopt-ls-linear | ✓ 1.41 ms(2/2) | ✓ 0.046 s(2/2) | ✓ 0.540 s(2/2) | △実行可能(最適と未証明) |
| glpk | ✓ 1.36 ms(2/2) | ✓ 1.097 s(2/2) | ✗解なし(時間切れ) | ✓ 0.115 s(2/2) |
| wingopt-ls | ✓ 3.05 ms(2/2) | ✓ 0.138 s(2/2) | ✓ 1.102 s(2/2) | △実行可能(最適と未証明) |
| cbc | ✓ 0.012 s(2/2) | ✓ 0.730 s(2/2) | ✗解なし(時間切れ) | ✓ 1.647 s(2/2) |
| scip | ✓ 0.010 s(2/2) | ✓ 1.281 s(2/2) | ✗解なし(時間切れ) | ✓ 1.234 s(2/2) |
| wingopt-cp-geometric | ✓ 0.18 ms(2/2) | ✓ 0.020 s(2/2) | ✗解なし(時間切れ) | ✓ 4.200 s(2/2) |
| wingopt-cp-linear | ✓ 0.24 ms(2/2) | ✓ 0.483 s(2/2) | ✗解なし(時間切れ) | ✓ 4.708 s(2/2) |
| wingopt-ls-noweighting | ✓ 9.34 ms(2/2) | ✓ 1.405 s(2/2) | ✗解なし(時間切れ) | △実行可能(最適と未証明) |
| wingopt-cp-norestarts | ✓ 0.20 ms(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✓ 3.021 s(2/2) |
| wingopt-cp-first-fail | ✓ 0.26 ms(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✓ 8.448 s(2/2) |
| wingopt-cp-input-order | ✓ 0.29 ms(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) | ✓ 8.308 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | n8 | n50 | n200 | cost-n16 |
| --- | ---: | ---: | ---: | ---: |
| wingopt-lp | —非対応 | —非対応 | —非対応 | —非対応 |
| glop | —非対応 | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | n_queens |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | n8・n50・n200・cost-n16 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-10T18:42:41+00:00 〜 2026-11-10T19:28:53+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
