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

- 最も良い方式は cbc(解けた数 6/6、時間の幾何平均 0.079 s)。
- wingopt で最も良いのは wingopt(解けた数 4/6、シフト付きの時間で cbc の 34.4 倍)。
- 最も大きい items14 で最速は cbc(0.267 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cbc | 6/6 | 0.079 s | 0.135 s | 995 |
| 2 | cpsat | 6/6 | 0.046 s | 0.151 s | - |
| 3 | highs | 6/6 | 0.111 s | 0.166 s | 933 |
| 4 | scip | 6/6 | 0.058 s | 0.704 s | 10,893 |
| 5 | glpk | 5/6 | 0.032 s | 3.420 s | 31,904 |
| 6 | wingopt | 4/6 | 0.046 s | 4.628 s | 16,456 |
| 7 | wingopt-nointegrality | 4/6 | 0.070 s | 4.721 s | 23,692 |
| 8 | wingopt-lp | 0/6 | - | 20.0 s | - |
| 9 | glop | 0/6 | - | 20.0 s | - |
| 10 | pdlp | 0/6 | - | 20.0 s | - |
| 11 | clp | 0/6 | - | 20.0 s | - |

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
| cpsat | Google | `assignment/cpsat` | cpsat | 既定 | ✓最適 6 |
| highs | HiGHS | `assignment/highspy` | highs | 既定 | ✓最適 6 |
| scip | SCIP | `assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| glpk | GLPK | `assignment/glpk` | glpk | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nointegrality | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=best_first, mip.objective_integrality=False | ✓最適 4 △実行可能(最適と未証明) 2 |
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
| cbc | ✓ 0.022 s(2/2) | ✓ 0.086 s(2/2) | ✓ 0.260 s(2/2) |
| cpsat | ✓ 0.012 s(2/2) | ✓ 0.023 s(2/2) | ✓ 0.343 s(2/2) |
| highs | ✓ 0.042 s(2/2) | ✓ 0.093 s(2/2) | ✓ 0.350 s(2/2) |
| scip | ✓ 0.014 s(2/2) | ✓ 0.016 s(2/2) | ✓ 0.887 s(2/2) |
| glpk | ✓ 1.59 ms(2/2) | ✓ 0.039 s(2/2) | △ 9.313 s(1/2) |
| wingopt | ✓ 4.83 ms(2/2) | ✓ 0.429 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nointegrality | ✓ 7.85 ms(2/2) | ✓ 0.623 s(2/2) | △実行可能(最適と未証明) |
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
| 実行した期間 | 2026-11-02T11:49:32+00:00 〜 2026-11-02T11:54:13+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | 1674ef52e7e1273639fb60a53464be55312db940(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `437f7a25e70909c13bffacca0154814d553ed09d+dirty`・wingopt `1674ef52e7e1273639fb60a53464be55312db940(release)` |
