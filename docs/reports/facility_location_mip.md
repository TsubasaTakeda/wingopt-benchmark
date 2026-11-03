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

- 最も良い方式は wingopt-weak(解けた数 4/4、時間の幾何平均 0.030 s)。
- wingopt の wingopt-weak が最も良い方式。
- 最も大きい 20x60 で最速は wingopt-weak(0.133 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt-weak | 4/4 | 0.030 s | 0.070 s | 3,590 |
| 2 | glpk | 4/4 | 0.030 s | 0.082 s | 1,415 |
| 3 | wingopt-nopropagation | 4/4 | 0.038 s | 0.124 s | 1,924 |
| 4 | wingopt | 4/4 | 0.042 s | 0.130 s | 2,102 |
| 5 | wingopt-bound-flipping | 4/4 | 0.040 s | 0.133 s | 2,176 |
| 6 | cbc-weak | 4/4 | 0.198 s | 0.231 s | 1,264 |
| 7 | cbc | 4/4 | 0.313 s | 0.410 s | 986 |
| 8 | highs | 4/4 | 0.305 s | 0.519 s | 2,430 |
| 9 | cpsat | 4/4 | 0.747 s | 1.112 s | - |
| 10 | scip | 4/4 | 1.223 s | 2.107 s | 6,038 |
| 11 | wingopt-lp | 0/4 | - | 30.0 s | - |
| 12 | glop | 0/4 | - | 30.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | pdlp | 0/4 | - | 30.0 s | - |
| 14 | clp | 0/4 | - | 30.0 s | - |

---


## 問題

どの倉庫(施設)を開き、各顧客へどの倉庫からどれだけ運ぶかを決めて、開設費と輸送費の合計を最小にする問題です。0-1 変数(開くか)と連続変数(輸送量)の両方を持つ MIP で、LP 緩和の強さ(定式化の良し悪し)がソルバーの速さに大きく効きます。(解説:[facility_location.md](../problems/facility_location.md))

![解の例](facility_location_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-weak | wingopt | `flow/wingopt` | wingopt.mip | 制約=demand+capacity | ✓最適 4 |
| glpk | GLPK | `flow/glpk` | glpk | 既定 | ✓最適 4 |
| wingopt-nopropagation | wingopt | `flow/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 4 |
| wingopt | wingopt | `flow/wingopt` | wingopt.mip | 既定 | ✓最適 4 |
| wingopt-bound-flipping | wingopt | `flow/wingopt` | wingopt.mip | lp.simplex.dual_ratio=bound_flipping | ✓最適 4 |
| cbc-weak | COIN-OR | `flow/pulp` | cbc | 制約=demand+capacity | ✓最適 4 |
| cbc | COIN-OR | `flow/pulp` | cbc | 既定 | ✓最適 4 |
| highs | HiGHS | `flow/highspy` | highs | 既定 | ✓最適 4 |
| cpsat | Google | `flow/cpsat` | cpsat | 既定 | ✓最適 4 |
| scip | SCIP | `flow/pyscipopt` | scip | 既定 | ✓最適 4 |
| wingopt-lp | wingopt | `flow/wingopt` | wingopt.lp | 既定 | —非対応 4 |
| glop | Google | `flow/ortools` | glop | 既定 | —非対応 4 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| pdlp | Google | `flow/ortools` | pdlp | 既定 | —非対応 4 |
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

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 10x30 | 20x60 |
| --- | ---: | ---: |
| wingopt-weak | ✓ 7.35 ms(2/2) | ✓ 0.120 s(2/2) |
| glpk | ✓ 6.74 ms(2/2) | ✓ 0.129 s(2/2) |
| wingopt-nopropagation | ✓ 8.67 ms(2/2) | ✓ 0.170 s(2/2) |
| wingopt | ✓ 9.64 ms(2/2) | ✓ 0.179 s(2/2) |
| wingopt-bound-flipping | ✓ 8.09 ms(2/2) | ✓ 0.193 s(2/2) |
| cbc-weak | ✓ 0.136 s(2/2) | ✓ 0.289 s(2/2) |
| cbc | ✓ 0.160 s(2/2) | ✓ 0.611 s(2/2) |
| highs | ✓ 0.145 s(2/2) | ✓ 0.640 s(2/2) |
| cpsat | ✓ 0.331 s(2/2) | ✓ 1.685 s(2/2) |
| scip | ✓ 0.528 s(2/2) | ✓ 2.833 s(2/2) |
| wingopt-lp | —非対応 | —非対応 |
| glop | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 10x30 | 20x60 |
| --- | ---: | ---: |
| pdlp | —非対応 | —非対応 |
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
| 実行した期間 | 2026-11-03T02:38:40+00:00 〜 2026-11-03T02:41:34+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `d3957652b941c8a0c830c5d8867640b9413d3e94+dirty`・wingopt `cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)` |
