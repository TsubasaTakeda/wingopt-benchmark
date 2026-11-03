---
marp: true
paginate: true
title: "lot_sizing_mip"
style: |
  section { font-size: 22px; }
  table { font-size: 13px; }
  section img { max-height: 470px; }
  section.dense { font-size: 15px; }
  section.dense table { font-size: 11px; }
  section.dense th, section.dense td { padding: 3px 8px; }
---

<!-- このファイルは just report が結果から生成する。手で編集しない(規則は docs/reports/README.md) -->

# lot_sizing_mip

ロットサイジング(0-1 と連続の MIP)で、全ソルバーと wingopt の MIP の工夫を大きさごとに比べる

## 結論

- 最も良い方式は cpsat(解けた数 6/6、時間の幾何平均 0.633 s)。
- wingopt で最も良いのは wingopt-depth-first(解けた数 2/6、シフト付きの時間で cpsat の 26.6 倍)。
- 最も大きい 10x20 で最速は scip(1.335 s)。

**正しさの食い違い**(全件は最後の「詳細:正しさの食い違い」):

- wingopt:1/6 回(制約の違反 計 0 件・目的値の食い違い 計 0 件・エラー 1 回)
- wingopt-nointegrality:1/6 回(制約の違反 計 0 件・目的値の食い違い 計 0 件・エラー 1 回)
- wingopt-norounding:1/6 回(制約の違反 計 0 件・目的値の食い違い 計 0 件・エラー 1 回)
- wingopt-depth-first:1/6 回(制約の違反 計 0 件・目的値の食い違い 計 0 件・エラー 1 回)
- cbc:1/6 回(制約の違反 計 90 件・目的値の食い違い 計 0 件・エラー 0 回)

---

<!-- _class: dense -->

## 結論:方式ごとの要約(1/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | cpsat | 6/6 | 0.633 s | 1.251 s | - |
| 2 | scip | 6/6 | 0.841 s | 1.593 s | 2,030 |
| 3 | highs-big-m | 6/6 | 0.901 s | 1.683 s | 3,663 |
| 4 | highs | 6/6 | 0.908 s | 1.877 s | 3,522 |
| 5 | cbc | 5/6 | 0.691 s | 5.118 s | 2,763 |
| 6 | glpk | 2/6 | 0.318 s | 27.0 s | 4,346 |
| 7 | wingopt-depth-first | 2/6 | 5.010 s | 33.2 s | 156,001 |
| 8 | wingopt | 2/6 | 5.911 s | 35.5 s | 76,390 |
| 9 | wingopt-norounding | 2/6 | 9.931 s | 39.2 s | 76,390 |
| 10 | wingopt-nointegrality | 2/6 | 10.5 s | 39.7 s | 76,390 |
| 11 | wingopt-first | 2/6 | 14.6 s | 42.5 s | 119,035 |
| 12 | wingopt-nowarm | 2/6 | 22.8 s | 45.6 s | 1,884,458 |

---

<!-- _class: dense -->

## 結論:方式ごとの要約(2/2)
| 順 | 方式 | 解けた数 | 時間(解けた回) | 時間(シフト 10 秒・未解決は制限値) | 反復回数(平均) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 13 | wingopt-nopropagation | 0/6 | - | 60.0 s | - |
| 14 | wingopt-lp | 0/6 | - | 60.0 s | - |
| 15 | wingopt-big-m | 0/6 | - | 60.0 s | - |
| 16 | glop | 0/6 | - | 60.0 s | - |
| 17 | pdlp | 0/6 | - | 60.0 s | - |
| 18 | clp | 0/6 | - | 60.0 s | - |

---


## 問題

複数の製品を、期間ごとの需要に間に合うよう、どの期間にどれだけ作るかを決める問題です。製品を作る期間には段取り(機械の切り替え)の費用と時間がかかり、作り溜めると在庫の費用がかかります。段取りの 0-1 変数と、生産量・在庫の連続変数を「大きな M」でつなぐため、M の強さと切除平面(MIR など)の効き方を比べます。(解説:[lot_sizing.md](../problems/lot_sizing.md))

![解の例](lot_sizing_mip/solution.svg)

---

<!-- _class: dense -->

## 比べた定式化とソルバー(1/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| cpsat | Google | `setup/cpsat` | cpsat | 既定 | ✓最適 6 |
| scip | SCIP | `setup/pyscipopt` | scip | 既定 | ✓最適 6 |
| highs-big-m | HiGHS | `setup/highspy` | highs | 制約=balance+capacity+setup_big_m | ✓最適 6 |
| highs | HiGHS | `setup/highspy` | highs | 既定 | ✓最適 6 |
| cbc | COIN-OR | `setup/pulp` | cbc | 既定 | ✓最適 5 △実行可能(最適と未証明) 1 |
| glpk | GLPK | `setup/glpk` | glpk | 既定 | △実行可能(最適と未証明) 4 ✓最適 2 |
| wingopt-depth-first | wingopt | `setup/wingopt` | wingopt.mip | mip.node_selection=depth_first | ✗解なし(時間切れ) 3 ✓最適 2 ✗エラー 1 |
| wingopt | wingopt | `setup/wingopt` | wingopt.mip | 既定 | ✗解なし(時間切れ) 3 ✓最適 2 ✗エラー 1 |
| wingopt-norounding | wingopt | `setup/wingopt` | wingopt.mip | mip.rounding=False | ✗解なし(時間切れ) 3 ✓最適 2 ✗エラー 1 |
| wingopt-nointegrality | wingopt | `setup/wingopt` | wingopt.mip | mip.objective_integrality=False | ✗解なし(時間切れ) 3 ✓最適 2 ✗エラー 1 |
| wingopt-first | wingopt | `setup/wingopt` | wingopt.mip | mip.branching=first | ✗解なし(時間切れ) 3 ✓最適 2 △実行可能(最適と未証明) 1 |
| wingopt-nowarm | wingopt | `setup/wingopt` | wingopt.mip | mip.warm_start=False | ✗解なし(時間切れ) 4 ✓最適 2 |

---

<!-- _class: dense -->

## 比べた定式化とソルバー(2/2)
| 方式 | 系統 | 定式化 | ソルバー | 設定 | 状態 |
| --- | --- | --- | --- | --- | --- |
| wingopt-nopropagation | wingopt | `setup/wingopt` | wingopt.mip | mip.propagation=False | ✗解なし(時間切れ) 4 △実行可能(最適と未証明) 2 |
| wingopt-lp | wingopt | `setup/wingopt` | wingopt.lp | 既定 | —非対応 6 |
| wingopt-big-m | wingopt | `setup/wingopt` | wingopt.mip | 制約=balance+capacity+setup_big_m | ✗解なし(時間切れ) 4 △実行可能(最適と未証明) 2 |
| glop | Google | `setup/ortools` | glop | 既定 | —非対応 6 |
| pdlp | Google | `setup/ortools` | pdlp | 既定 | —非対応 6 |
| clp | COIN-OR | `setup/ortools` | clp | 既定 | —非対応 6 |

---


## 結果のまとめ:インスタンス × 方式

![インスタンス × 方式の時間](lot_sizing_mip/heatmap.svg)

---

## 結果のまとめ:性能プロファイル

![性能プロファイル](lot_sizing_mip/profile.svg)

---

## 結果のまとめ:大きさごとの時間

![大きさごとの時間](lot_sizing_mip/scaling.svg)

---

## 詳細:反復回数

![反復回数](lot_sizing_mip/iterations.svg)

---

## 詳細:暫定値の収束

![暫定値の収束](lot_sizing_mip/convergence.svg)

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(1/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 4x10 | 6x15 | 10x20 |
| --- | ---: | ---: | ---: |
| cpsat | ✓ 0.100 s(2/2) | ✓ 0.865 s(2/2) | ✓ 2.930 s(2/2) |
| scip | ✓ 0.324 s(2/2) | ✓ 1.590 s(2/2) | ✓ 1.156 s(2/2) |
| highs-big-m | ✓ 0.298 s(2/2) | ✓ 1.667 s(2/2) | ✓ 1.473 s(2/2) |
| highs | ✓ 0.174 s(2/2) | ✓ 2.025 s(2/2) | ✓ 2.126 s(2/2) |
| cbc | ✓ 0.181 s(2/2) | ✓ 1.477 s(2/2) | △ 2.191 s(1/2) |
| glpk | ✓ 0.318 s(2/2) | △実行可能(最適と未証明) | △実行可能(最適と未証明) |
| wingopt-depth-first | ✓ 5.010 s(2/2) | ✗解なし(時間切れ) | ✗エラー ✗解なし(時間切れ) |
| wingopt | ✓ 5.911 s(2/2) | ✗解なし(時間切れ) | ✗エラー ✗解なし(時間切れ) |
| wingopt-norounding | ✓ 9.931 s(2/2) | ✗解なし(時間切れ) | ✗エラー ✗解なし(時間切れ) |
| wingopt-nointegrality | ✓ 10.5 s(2/2) | ✗解なし(時間切れ) | ✗エラー ✗解なし(時間切れ) |
| wingopt-first | ✓ 14.6 s(2/2) | △実行可能(最適と未証明) ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-nowarm | ✓ 22.8 s(2/2) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |

---

<!-- _class: dense -->

## 詳細:インスタンスごとの値(2/2)
記号:✓ 全て解けた・△ 一部だけ解けた・✗ 解けなかった・— 非対応。時間は解けた回の幾何平均(括弧は解けた回数)。

| 方式 | 4x10 | 6x15 | 10x20 |
| --- | ---: | ---: | ---: |
| wingopt-nopropagation | △実行可能(最適と未証明) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| wingopt-lp | —非対応 | —非対応 | —非対応 |
| wingopt-big-m | △実行可能(最適と未証明) | ✗解なし(時間切れ) | ✗解なし(時間切れ) |
| glop | —非対応 | —非対応 | —非対応 |
| pdlp | —非対応 | —非対応 | —非対応 |
| clp | —非対応 | —非対応 | —非対応 |

---

<!-- _class: dense -->

## 詳細:正しさの食い違い
検証で違反・目的値の食い違い・エラーが見つかった回の全件です。

- wingopt | 10x20 | seed 1:エラー(LP 緩和を解けませんでした:双対単体法の枢軸が小さすぎます(数値的な問題))
- wingopt-nointegrality | 10x20 | seed 1:エラー(LP 緩和を解けませんでした:双対単体法の枢軸が小さすぎます(数値的な問題))
- wingopt-norounding | 10x20 | seed 1:エラー(LP 緩和を解けませんでした:双対単体法の枢軸が小さすぎます(数値的な問題))
- wingopt-depth-first | 10x20 | seed 1:エラー(LP 緩和を解けませんでした:双対単体法の枢軸が小さすぎます(数値的な問題))
- cbc | 10x20 | seed 1:制約の違反 90 件、目的値の食い違い 0 件

---


<!-- _class: dense -->

## 実験条件

| 項目 | 値 |
| --- | --- |
| 問題 | lot_sizing |
| 時間制限 | 60.0 秒(total) |
| スレッド数 | 1 |
| seed | 0, 1(繰り返し 1 回) |
| インスタンス | 4x10・6x15・10x20 |
| 時間の測り方 | ソルバー自身の時間(取れなければ求解の呼び出しの壁時計)。モデルの構築・受け渡しは含めない |
| 実行した期間 | 2026-11-03T05:30:21+00:00 〜 2026-11-03T06:19:25+00:00 |
| OS | Windows-11-10.0.26300-SP0 |
| CPU | AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD(16 論理コア) |
| Python | 3.14.6 |
| パッケージ | wingopt-bench 0.0.0・pulp 4.2.0・cbcbox 2.929・pyscipopt 6.3.0・ortools 9.15.6755・highspy 1.15.1・swiglpk 5.0.13・wingopt 0.0.0 |
| 測った wingopt | cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)(`just wingopt-wheel` で作った wheel) |
| commit | wingopt-bench `cd0ae5f143d74fbd5712efb97a1aeb19cb1c4659+dirty`・wingopt `cbeb8ba0f7c06b192af2567077a9cab524260ff3(release)` |
