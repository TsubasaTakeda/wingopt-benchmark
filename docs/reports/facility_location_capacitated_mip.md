---
marp: true
paginate: true
title: "facility_location_capacitated_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# facility_location_capacitated_mip

容量のきつい施設配置問題(0-1 と連続の MIP。容量の合計は需要の 1.5 倍)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は wingopt(解けた数 6/6、時間の幾何平均 1.580 s)。
- wingopt の wingopt が最も良い方式。
- 最も大きい 80x200 で最速は glpk(13.9 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | wingopt | 6/6 | 1.580 s | 4.733 s | 14,040 |
| 2 | wingopt-first | 6/6 | 1.800 s | 4.854 s | 14,990 |
| 3 | wingopt-norounding | 6/6 | 1.893 s | 4.961 s | 15,208 |
| 4 | wingopt-nointegrality | 6/6 | 1.672 s | 4.987 s | 14,040 |
| 5 | wingopt-nopropagation | 6/6 | 1.701 s | 5.083 s | 12,990 |
| 6 | glpk | 6/6 | 2.211 s | 6.418 s | 11,803 |
| 7 | cbc | 6/6 | 3.409 s | 6.955 s | 11,797 |
| 8 | scip | 6/6 | 7.028 s | 9.713 s | 18,937 |
| 9 | highs | 6/6 | 5.815 s | 10.4 s | 10,934 |
| 10 | cpsat | 5/6 | 7.276 s | 15.5 s | - |
| 11 | wingopt-depth-first | 4/6 | 3.246 s | 17.0 s | 29,261 |
| 12 | wingopt-nowarm | 3/6 | 2.166 s | 25.6 s | 62,865 |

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

どの倉庫(施設)を開き、各顧客へどの倉庫からどれだけ運ぶかを決めて、開設費と輸送費の合計を最小にする問題です。0-1 変数(開くか)と連続変数(輸送量)の両方を持つ MIP で、LP 緩和の強さ(定式化の良し悪し)がソルバーの速さに大きく効きます。(解説:[facility_location.md](../problems/facility_location.md))

![解の例](facility_location_capacitated_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt | wingopt | `flow/wingopt` | wingopt.mip | 既定 | ✓最適 6 |
| wingopt-first | wingopt | `flow/wingopt` | wingopt.mip | mip.branching=first | ✓最適 6 |
| wingopt-norounding | wingopt | `flow/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 6 |
| wingopt-nointegrality | wingopt | `flow/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 6 |
| wingopt-nopropagation | wingopt | `flow/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 6 |
| glpk | GLPK | `flow/glpk` | glpk | 既定 | ✓最適 6 |
| cbc | COIN-OR | `flow/pulp` | cbc | 既定 | ✓最適 6 |
| scip | SCIP | `flow/pyscipopt` | scip | 既定 | ✓最適 6 |
| highs | HiGHS | `flow/highspy` | highs | 既定 | ✓最適 6 |
| cpsat | Google | `flow/cpsat` | cpsat | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-depth-first | wingopt | `flow/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✓最適 4 △実行可能(最適と未証明) 2 |
| wingopt-nowarm | wingopt | `flow/wingopt` | wingopt.mip | mip.warm_start=False | ✓最適 3 △実行可能(最適と未証明) 3 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-lp | wingopt | `flow/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| glop | Google | `flow/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `flow/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `flow/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](facility_location_capacitated_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](facility_location_capacitated_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](facility_location_capacitated_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](facility_location_capacitated_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](facility_location_capacitated_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x60 | 50x150 | 80x200 |
| --- | ---: | ---: | ---: |
| wingopt | ✓ 0.111 s(2/2) | ✓ 2.421 s(2/2) | ✓ 14.6 s(2/2) |
| wingopt-first | ✓ 0.151 s(2/2) | ✓ 2.638 s(2/2) | ✓ 14.6 s(2/2) |
| wingopt-norounding | ✓ 0.161 s(2/2) | ✓ 2.804 s(2/2) | ✓ 15.0 s(2/2) |
| wingopt-nointegrality | ✓ 0.104 s(2/2) | ✓ 3.304 s(2/2) | ✓ 13.6 s(2/2) |
| wingopt-nopropagation | ✓ 0.115 s(2/2) | ✓ 2.657 s(2/2) | ✓ 16.1 s(2/2) |
| glpk | ✓ 0.135 s(2/2) | ✓ 6.326 s(2/2) | ✓ 12.6 s(2/2) |
| cbc | ✓ 0.334 s(2/2) | ✓ 6.457 s(2/2) | ✓ 18.4 s(2/2) |
| scip | ✓ 1.425 s(2/2) | ✓ 13.1 s(2/2) | ✓ 18.7 s(2/2) |
| highs | ✓ 0.676 s(2/2) | ✓ 15.0 s(2/2) | ✓ 19.4 s(2/2) |
| cpsat | ✓ 1.767 s(2/2) | ✓ 14.2 s(2/2) | △ 32.4 s(1/2) |
| wingopt-depth-first | ✓ 0.644 s(2/2) | ✓ 16.4 s(2/2) | △実行可能(最適と未証明) |
| wingopt-nowarm | ✓ 0.487 s(2/2) | △ 42.8 s(1/2) | △実行可能(最適と未証明) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 20x60 | 50x150 | 80x200 |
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
| 問題 | facility_location |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 20x60・50x150・80x200 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-03T06:19:32+00:00 〜 2026-11-03T06:40:19+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `cd0ae5f143d74fbd5712efb97a1aeb19cb1c4659+dirty`・wingopt `cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)` |
