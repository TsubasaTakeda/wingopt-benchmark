---
marp: true
paginate: true
title: "set_cover_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# set_cover_mip

集合被覆問題(0-1 だけの MIP)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は cbc(解けた数 6/6、時間の幾何平均 1.606 s)。
- wingopt で最も良いのは wingopt-nopropagation(解けた数 5/6、シフト付きの時間で cbc の 3.5 倍)。
- 最も大きい unicost-100x500 で最速は scip(13.3 s)。

正しさの食い違いはありません(全ての解が制約を満たし、目的値の再計算が申告と一致)。

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cbc | 6/6 | 1.606 s | 6.015 s | 150,861 |
| 2 | highs | 6/6 | 3.265 s | 10.9 s | 198,444 |
| 3 | scip | 5/6 | 1.748 s | 11.7 s | 23,100 |
| 4 | wingopt-nopropagation | 5/6 | 1.207 s | 20.8 s | 449,717 |
| 5 | wingopt | 5/6 | 1.260 s | 20.9 s | 449,716 |
| 6 | wingopt-norounding | 4/6 | 0.646 s | 21.7 s | 259,896 |
| 7 | wingopt-nointegrality | 4/6 | 0.600 s | 24.2 s | 294,592 |
| 8 | wingopt-first | 2/6 | 7.37 ms | 26.6 s | 218 |
| 9 | glpk | 2/6 | 0.024 s | 26.6 s | 426 |
| 10 | wingopt-nowarm | 2/6 | 0.039 s | 26.6 s | 1,546 |
| 11 | wingopt-depth-first | 2/6 | 0.045 s | 26.7 s | 1,179 |
| 12 | wingopt-lp | 0/6 | - | 60.0 s | - |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | cpsat | 0/6 | - | 60.0 s | - |
| 14 | glop | 0/6 | - | 60.0 s | - |
| 15 | pdlp | 0/6 | - | 60.0 s | - |
| 16 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

いくつかの候補(集合)のそれぞれが、どの要素を覆うかが決まっているとき、全ての要素を覆う候補の組み合わせを、費用の合計が最小になるように選ぶ問題です。変数は 0-1 だけで、制約は全て「どれか 1 つ以上を選ぶ」という形です。LP 緩和の限界の強さ・分枝の選び方・丸めの効き方を比べます。(解説:[set_cover.md](../problems/set_cover.md))

![解の例](set_cover_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cbc | COIN-OR | `binary/pulp` | cbc | 既定 | ✓最適 6 |
| highs | HiGHS | `binary/highspy` | highs | 既定 | ✓最適 6 |
| scip | SCIP | `binary/pyscipopt` | scip | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| wingopt-nopropagation | wingopt | `binary/wingopt` | wingopt.mip | mip.propagation=False | ✓最適 5 ✗解なし(時間切れ) 1 |
| wingopt | wingopt | `binary/wingopt` | wingopt.mip | 既定 | ✓最適 5 ✗解なし(時間切れ) 1 |
| wingopt-norounding | wingopt | `binary/wingopt` | wingopt.mip | mip.rounding=False | ✓最適 4 ✗解なし(時間切れ) 1 △実行可能(最適と未証明) 1 |
| wingopt-nointegrality | wingopt | `binary/wingopt` | wingopt.mip | mip.objective_integrality=False | ✓最適 4 ✗解なし(時間切れ) 1 △実行可能(最適と未証明) 1 |
| wingopt-first | wingopt | `binary/wingopt` | wingopt.mip | mip.branching=first | △実行可能(最適と未証明) 4 ✓最適 2 |
| glpk | GLPK | `binary/glpk` | glpk | 既定 | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-nowarm | wingopt | `binary/wingopt` | wingopt.mip | mip.warm_start=False | ✓最適 2 ✗解なし(時間切れ) 2 △実行可能(最適と未証明) 2 |
| wingopt-depth-first | wingopt | `binary/wingopt` | wingopt.mip | mip.node_selection=depth_first | △実行可能(最適と未証明) 3 ✓最適 2 ✗解なし(時間切れ) 1 |
| wingopt-lp | wingopt | `binary/wingopt` | wingopt.lp | 既定 | —非対応 6 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cpsat | Google | `binary/cpsat` | cpsat | 既定 | △実行可能(最適と未証明) 6 |
| glop | Google | `binary/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `binary/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `binary/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](set_cover_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](set_cover_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](set_cover_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](set_cover_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](set_cover_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x1000 | 500x5000 | unicost-100x500 |
| --- | ---: | ---: | ---: |
| cbc | ✓ 0.050 s(2/2) | ✓ 6.157 s(2/2) | ✓ 13.4 s(2/2) |
| highs | ✓ 0.096 s(2/2) | ✓ 15.1 s(2/2) | ✓ 24.2 s(2/2) |
| scip | ✓ 0.075 s(2/2) | ✓ 14.9 s(2/2) | △ 13.3 s(1/2) |
| wingopt-nopropagation | ✓ 6.50 ms(2/2) | △ 26.5 s(1/2) | ✓ 47.8 s(2/2) |
| wingopt | ✓ 7.21 ms(2/2) | △ 26.3 s(1/2) | ✓ 48.3 s(2/2) |
| wingopt-norounding | ✓ 0.012 s(2/2) | △ 25.7 s(1/2) | △ 47.5 s(1/2) |
| wingopt-nointegrality | ✓ 7.61 ms(2/2) | △ 49.2 s(1/2) | △ 45.5 s(1/2) |
| wingopt-first | ✓ 7.37 ms(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| glpk | ✓ 0.024 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-nowarm | ✓ 0.039 s(2/2) | ✗解なし(時間切れ) | △実行可能(最適と未証明) |
| wingopt-depth-first | ✓ 0.045 s(2/2) | △実行可能(最適と未証明) ✗解なし(時間切れ) | △実行可能(最適と未証明) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 200x1000 | 500x5000 | unicost-100x500 |
| --- | ---: | ---: | ---: |
| cpsat | △実行可能(最適と未証明) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | set_cover |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 200x1000・500x5000・unicost-100x500 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-03T04:16:19+00:00 〜 2026-11-03T04:59:53+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `cd0ae5f143d74fbd5712efb97a1aeb19cb1c4659`・wingopt `cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)` |
