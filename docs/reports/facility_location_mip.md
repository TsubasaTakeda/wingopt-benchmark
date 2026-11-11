---
marp: true
paginate: true
title: "facility_location_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# facility_location_mip

施設配置問題(MIP)で、全ソルバーと、強い結び付けの制約の有無を大きさごとに比べる

## 結論

- 最も良い方式は glpk(解けた数 4/4、時間の幾何平均 0.033 s)。
- wingopt で最も良いのは wingopt-weak(解けた数 4/4、シフト付きの時間で glpk の 2.0 倍)。
- 最も大きい 20x60 で最速は glpk(0.157 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | glpk | 4/4 | 0.033 s | 0.083 s | 1,415 |
| 2 | wingopt-weak | 4/4 | 0.095 s | 0.169 s | 9,196 |
| 3 | cbc-weak | 4/4 | 0.227 s | 0.269 s | 1,264 |
| 4 | wingopt-nomircuts | 4/4 | 0.113 s | 0.440 s | 8,411 |
| 5 | cbc | 4/4 | 0.389 s | 0.474 s | 986 |
| 6 | highs | 4/4 | 0.321 s | 0.554 s | 2,430 |
| 7 | wingopt-norins | 4/4 | 0.207 s | 0.653 s | 5,988 |
| 8 | wingopt-nopropagation | 4/4 | 0.250 s | 0.780 s | 7,801 |
| 9 | wingopt-nofixpropagate | 4/4 | 0.250 s | 0.784 s | 8,166 |
| 10 | wingopt-noexactlyone | 4/4 | 0.239 s | 0.790 s | 8,560 |
| 11 | wingopt-covercuts-nolifting | 4/4 | 0.241 s | 0.794 s | 8,560 |
| 12 | wingopt-mircuts | 4/4 | 0.237 s | 0.796 s | 8,560 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-bound-flipping | 4/4 | 0.240 s | 0.825 s | 7,471 |
| 14 | wingopt-nosymmetry | 4/4 | 0.247 s | 0.829 s | 8,560 |
| 15 | wingopt-nodivebacktracking | 4/4 | 0.255 s | 0.831 s | 8,554 |
| 16 | wingopt | 4/4 | 0.245 s | 0.834 s | 8,560 |
| 17 | wingopt-covercuts | 4/4 | 0.283 s | 0.953 s | 8,560 |
| 18 | cpsat | 4/4 | 0.795 s | 1.194 s | - |
| 19 | scip | 4/4 | 1.371 s | 2.417 s | 6,038 |
| 20 | wingopt-lp | 0/4 | - | 30.0 s | - |
| 21 | wingopt-cp | 0/4 | - | 30.0 s | - |
| 22 | wingopt-ls | 0/4 | - | 30.0 s | - |
| 23 | glop | 0/4 | - | 30.0 s | - |
| 24 | pdlp | 0/4 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(3/3)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | clp | 0/4 | - | 30.0 s | - |

---


## 問題

どの倉庫(施設)を開き、各顧客へどの倉庫からどれだけ運ぶかを決めて、開設費と輸送費の合計を最小にする問題です。0-1 変数(開くか)と連続変数(輸送量)の両方を持つ MIP で、LP 緩和の強さ(定式化の良し悪し)がソルバーの速さに大きく効きます。(解説:[facility_location.md](../problems/facility_location.md))

![解の例](facility_location_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| glpk | GLPK | `flow/glpk` | glpk | 既定 | ✓最適 4 |
| wingopt-weak | wingopt | `flow/wingopt` | wingopt.mip | 制約=demand+capacity | ✓最適 4 |
| cbc-weak | COIN-OR | `flow/pulp` | cbc | 制約=demand+capacity | ✓最適 4 |
| wingopt-nomircuts | wingopt | `flow/wingopt` | wingopt.mip | mip.mir_cuts=off | ✓最適 4 |
| cbc | COIN-OR | `flow/pulp` | cbc | 既定 | ✓最適 4 |
| highs | HiGHS | `flow/highspy` | highs | 既定 | ✓最適 4 |
| wingopt-norins | wingopt | `flow/wingopt` | wingopt.mip | mip.rins=False | ✓最適 4 |
| wingopt-nopropagation | wingopt | `flow/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 4 |
| wingopt-nofixpropagate | wingopt | `flow/wingopt` | wingopt.mip | mip.fix_propagate=False | ✓最適 4 |
| wingopt-noexactlyone | wingopt | `flow/wingopt` | wingopt.mip | mip.exactly_one=False | ✓最適 4 |
| wingopt-covercuts-nolifting | wingopt | `flow/wingopt` | wingopt.mip | mip.cover_cuts=True, mip.cover_lifting=False | ✓最適 4 |
| wingopt-mircuts | wingopt | `flow/wingopt` | wingopt.mip | mip.mir_cuts=on | ✓最適 4 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-bound-flipping | wingopt | `flow/wingopt` | wingopt.mip | lp.simplex.dual_ratio=bound_flipping | ✓最適 4 |
| wingopt-nosymmetry | wingopt | `flow/wingopt` | wingopt.mip | mip.symmetry=False | ✓最適 4 |
| wingopt-nodivebacktracking | wingopt | `flow/wingopt` | wingopt.mip | mip.dive_backtracking=False | ✓最適 4 |
| wingopt | wingopt | `flow/wingopt` | wingopt.mip | 既定 | ✓最適 4 |
| wingopt-covercuts | wingopt | `flow/wingopt` | wingopt.mip | mip.cover_cuts=True | ✓最適 4 |
| cpsat | Google | `flow/cpsat` | cpsat | 既定 | ✓最適 4 |
| scip | SCIP | `flow/pyscipopt` | scip | 既定 | ✓最適 4 |
| wingopt-lp | wingopt | `flow/wingopt` | wingopt.lp | 既定 | —非対応 4 |
| wingopt-cp | wingopt | `flow/wingopt` | wingopt.cp | 既定 | —非対応 4 |
| wingopt-ls | wingopt | `flow/wingopt` | wingopt.ls | ls.iterations=1000000000000 | —非対応 4 |
| glop | Google | `flow/ortools` | glop | 既定 | —非対応 4 |
| pdlp | Google | `flow/ortools` | pdlp | 既定 | —非対応 4 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(3/3)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| clp | COIN-OR | `flow/ortools` | clp | 既定 | —非対応 4 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](facility_location_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](facility_location_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](facility_location_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](facility_location_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](facility_location_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 10x30 | 20x60 |
| --- | ---: | ---: |
| glpk | ✓ 8.28 ms(2/2) | ✓ 0.128 s(2/2) |
| wingopt-weak | ✓ 0.030 s(2/2) | ✓ 0.303 s(2/2) |
| cbc-weak | ✓ 0.143 s(2/2) | ✓ 0.359 s(2/2) |
| wingopt-nomircuts | ✓ 0.026 s(2/2) | ✓ 0.492 s(2/2) |
| cbc | ✓ 0.219 s(2/2) | ✓ 0.691 s(2/2) |
| highs | ✓ 0.152 s(2/2) | ✓ 0.676 s(2/2) |
| wingopt-norins | ✓ 0.047 s(2/2) | ✓ 0.916 s(2/2) |
| wingopt-nopropagation | ✓ 0.054 s(2/2) | ✓ 1.162 s(2/2) |
| wingopt-nofixpropagate | ✓ 0.055 s(2/2) | ✓ 1.137 s(2/2) |
| wingopt-noexactlyone | ✓ 0.050 s(2/2) | ✓ 1.148 s(2/2) |
| wingopt-covercuts-nolifting | ✓ 0.050 s(2/2) | ✓ 1.157 s(2/2) |
| wingopt-mircuts | ✓ 0.048 s(2/2) | ✓ 1.163 s(2/2) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 10x30 | 20x60 |
| --- | ---: | ---: |
| wingopt-bound-flipping | ✓ 0.050 s(2/2) | ✓ 1.150 s(2/2) |
| wingopt-nosymmetry | ✓ 0.048 s(2/2) | ✓ 1.275 s(2/2) |
| wingopt-nodivebacktracking | ✓ 0.049 s(2/2) | ✓ 1.335 s(2/2) |
| wingopt | ✓ 0.050 s(2/2) | ✓ 1.205 s(2/2) |
| wingopt-covercuts | ✓ 0.061 s(2/2) | ✓ 1.323 s(2/2) |
| cpsat | ✓ 0.347 s(2/2) | ✓ 1.824 s(2/2) |
| scip | ✓ 0.561 s(2/2) | ✓ 3.352 s(2/2) |
| wingopt-lp | —非対応 | —非対応 |
| wingopt-cp | —非対応 | —非対応 |
| wingopt-ls | —非対応 | —非対応 |
| glop | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(3/3)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 10x30 | 20x60 |
| --- | ---: | ---: |
| clp | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | facility_location |
| 時間制限 | 30.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 10x30・20x60 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-11T02:46:02+00:00 〜 2026-11-11T02:52:47+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | aaaffe8a6da2fd19960b93966aadba5ab519a509(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `fba6d11f0f026651051540179d6f712c99183411+dirty`・wingopt `aaaffe8a6da2fd19960b93966aadba5ab519a509(release)` |
