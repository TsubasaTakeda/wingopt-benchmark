---
marp: true
paginate: true
title: "bin_packing_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# bin_packing_mip

箱詰め問題(箱の数 → 最大の積載量の辞書式。品物 14〜20 個)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は highs(解けた数 6/6、時間の幾何平均 0.450 s)。
- wingopt で最も良いのは wingopt-first(解けた数 3/6、シフト付きの時間で highs の 36.0 倍)。
- 最も大きい items20 で最速は wingopt-first(0.299 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | highs | 6/6 | 0.450 s | 0.586 s | 6,043 |
| 2 | cpsat | 6/6 | 0.310 s | 0.866 s | - |
| 3 | scip | 6/6 | 0.816 s | 2.967 s | 55,469 |
| 4 | cbc | 4/6 | 0.320 s | 9.673 s | 3,132 |
| 5 | wingopt-first | 3/6 | 1.240 s | 21.1 s | 191,338 |
| 6 | wingopt-nowarm | 3/6 | 2.416 s | 24.3 s | 1,488,060 |
| 7 | wingopt-depth-first | 2/6 | 1.289 s | 30.7 s | 156,390 |
| 8 | wingopt | 2/6 | 1.291 s | 30.8 s | 153,778 |
| 9 | wingopt-norounding | 2/6 | 1.286 s | 30.8 s | 154,252 |
| 10 | glpk | 1/6 | 9.274 s | 46.5 s | 155,608 |
| 11 | wingopt-nointegrality | 1/6 | 35.2 s | 55.1 s | 919,960 |
| 12 | wingopt-nopropagation | 1/6 | 54.6 s | 59.1 s | 3,084,830 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 14 | glop | 0/6 | - | 60.0 s | - |
| 15 | pdlp | 0/6 | - | 60.0 s | - |
| 16 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

大きさの違う品物を、同じ容量の箱にできるだけ少ない数で詰める問題です。(解説:[bin_packing.md](../problems/bin_packing.md))

![解の例](bin_packing_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| highs | HiGHS | `assignment/highspy` | highs | 既定 | ✓最適 6 |
| cpsat | Google | `assignment/cpsat` | cpsat | 既定 | ✓最適 6 |
| scip | SCIP | `assignment/pyscipopt` | scip | 既定 | ✓最適 6 |
| cbc | COIN-OR | `assignment/pulp` | cbc | 既定 | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-first | wingopt | `assignment/wingopt` | wingopt.mip | mip.branching=first | △実行可能(最適と未証明) 3 ✓最適 3 |
| wingopt-nowarm | wingopt | `assignment/wingopt` | wingopt.mip | mip.warm_start=False | △実行可能(最適と未証明) 3 ✓最適 3 |
| wingopt-depth-first | wingopt | `assignment/wingopt` | wingopt.mip | mip.node_selection=depth_first | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt | wingopt | `assignment/wingopt` | wingopt.mip | 既定 | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-norounding | wingopt | `assignment/wingopt` | wingopt.mip | mip.rounding=False | △実行可能(最適と未証明) 4 ✓最適 2 |
| glpk | GLPK | `assignment/glpk` | glpk | 既定 | △実行可能(最適と未証明) 5 ✓最適 1 |
| wingopt-nointegrality | wingopt | `assignment/wingopt` | wingopt.mip | mip.objective_integrality=False | △実行可能(最適と未証明) 5 ✓最適 1 |
| wingopt-nopropagation | wingopt | `assignment/wingopt` | wingopt.mip | mip.propagation=False | △実行可能(最適と未証明) 5 ✓最適 1 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-lp | wingopt | `assignment/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| glop | Google | `assignment/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `assignment/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `assignment/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](bin_packing_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](bin_packing_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](bin_packing_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](bin_packing_mip/iterations.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | items14 | items17 | items20 |
| --- | ---: | ---: | ---: |
| highs | ✓ 0.347 s(2/2) | ✓ 0.304 s(2/2) | ✓ 0.860 s(2/2) |
| cpsat | ✓ 0.343 s(2/2) | ✓ 0.263 s(2/2) | ✓ 0.330 s(2/2) |
| scip | ✓ 0.865 s(2/2) | ✓ 0.579 s(2/2) | ✓ 1.083 s(2/2) |
| cbc | ✓ 0.258 s(2/2) | △ 0.148 s(1/2) | △ 1.063 s(1/2) |
| wingopt-first | △ 14.6 s(1/2) | △ 0.437 s(1/2) | △ 0.299 s(1/2) |
| wingopt-nowarm | △ 30.9 s(1/2) | △ 1.137 s(1/2) | △ 0.401 s(1/2) |
| wingopt-depth-first | △ 8.698 s(1/2) | △ 0.191 s(1/2) | △実行可能(最適と未証明) |
| wingopt | △ 8.799 s(1/2) | △ 0.189 s(1/2) | △実行可能(最適と未証明) |
| wingopt-norounding | △ 8.807 s(1/2) | △ 0.188 s(1/2) | △実行可能(最適と未証明) |
| glpk | △ 9.274 s(1/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-nointegrality | △ 35.2 s(1/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-nopropagation | △実行可能(最適と未証明) | △ 54.6 s(1/2) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | items14 | items17 | items20 |
| --- | ---: | ---: | ---: |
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
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | items14・items17・items20 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-03T06:40:26+00:00 〜 2026-11-03T07:23:24+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `cd0ae5f143d74fbd5712efb97a1aeb19cb1c4659+dirty`・wingopt `cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)` |
