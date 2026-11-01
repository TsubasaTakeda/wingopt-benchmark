---
marp: true
paginate: true
title: "bin_packing_solvers"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# bin_packing_solvers

箱詰め問題(箱の数 → 最大の積載量の辞書式)で、全ソルバーを大きさごとに比べる

## 結論

- 最も良い方式は cbc(解けた数 6/6、時間の幾何平均 0.077 s)。
- wingopt で最も良いのは wingopt(解けた数 4/6、シフト付きの時間で cbc の 35.7 倍)。
- 最も大きい items14 で最速は cbc(0.263 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cbc | 6/6 | 0.077 s | 0.132 s | 995 |
| 2 | highs | 6/6 | 0.089 s | 0.141 s | 933 |
| 3 | cpsat | 6/6 | 0.046 s | 0.148 s | - |
| 4 | scip | 6/6 | 0.057 s | 0.648 s | 10,893 |
| 5 | glpk | 5/6 | 0.030 s | 3.304 s | 31,904 |
| 6 | wingopt | 4/6 | 0.047 s | 4.694 s | 118,192 |
| 7 | wingopt-lp | 0/6 | - | 20.0 s | - |
| 8 | glop | 0/6 | - | 20.0 s | - |
| 9 | pdlp | 0/6 | - | 20.0 s | - |
| 10 | clp | 0/6 | - | 20.0 s | - |

---


## 問題

大きさの違う品物を、同じ容量の箱にできるだけ少ない数で詰める問題です。(解説:[bin_packing.md](../problems/bin_packing.md))

![解の例](bin_packing_solvers/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc | COIN-OR | `assignment/pulp` | cbc | 既定 | ✓最適 6 |
| highs | HiGHS | `assignment/highspy` | highs | 既定 | ✓最適 6 |
| cpsat | Google | `assignment/cpsat` | cpsat | 既定 | ✓最適 6 |
| scip | SCIP | `assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| glpk | GLPK | `assignment/glpk` | glpk | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-lp | wingopt | `assignment/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| glop | Google | `assignment/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `assignment/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `assignment/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](bin_packing_solvers/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](bin_packing_solvers/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](bin_packing_solvers/scaling.svg)

---

## 詳細:反復回数

![反復回数](bin_packing_solvers/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | items6 | items10 | items14 |
| --- | ---: | ---: | ---: |
| cbc | ✓ 0.020 s(2/2) | ✓ 0.091 s(2/2) | ✓ 0.251 s(2/2) |
| highs | ✓ 0.039 s(2/2) | ✓ 0.059 s(2/2) | ✓ 0.308 s(2/2) |
| cpsat | ✓ 0.014 s(2/2) | ✓ 0.021 s(2/2) | ✓ 0.329 s(2/2) |
| scip | ✓ 0.014 s(2/2) | ✓ 0.017 s(2/2) | ✓ 0.805 s(2/2) |
| glpk | ✓ 1.64 ms(2/2) | ✓ 0.034 s(2/2) | △ 8.349 s(1/2) |
| wingopt | ✓ 4.10 ms(2/2) | ✓ 0.550 s(2/2) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | bin_packing |
| 時間制限 | 20.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | items6・items10・items14 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-01T11:49:01+00:00 〜 2026-11-01T11:52:10+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 0d6df19f6b554e1119b4e3501d2bc08a55686cf3+dirty(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `1f41876b95572f7d95a819898e71877b406b6ec6`・wingopt `0d6df19f6b554e1119b4e3501d2bc08a55686cf3+dirty(release)` |
