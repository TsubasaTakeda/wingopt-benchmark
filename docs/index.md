# wingopt-bench

wingopt(Rust で 0 から作っている最適化ソルバー)と、ライセンスの要らない他のソルバーを、同じ問題・同じ条件で比べるベンチマークです。向き不向きに関わらず全てのソルバーで解き、扱えない組み合わせも「非対応」として結果に残します。

```mermaid
flowchart LR
    problems["問題<br/>LP・MIP・CP・スケジューリング"] --> formulations["定式化<br/>モデラーごと"]
    formulations --> solvers["ソルバー<br/>13 種"]
    solvers --> validate["検証<br/>制約と目的値を出力から再計算"]
    validate --> report["レポート<br/>サイト・スライド"]
```

この図の読み方:各問題を、モデラーごとの定式化で組み立てて全ソルバーで解き、出力を検証してからレポートにします。

## 比べるソルバー

| ソルバー | 系統 | 種類 | モデラー | ライセンス |
| --- | --- | --- | --- | --- |
| wingopt.lp | wingopt | LP(単体法・内点法) | wingopt | 未定(開発中) |
| wingopt.mip | wingopt | MIP(分枝限定法) | wingopt | 未定(開発中) |
| wingopt.cp | wingopt | 制約プログラミング(整数。伝播と深さ優先の探索) | wingopt | 未定(開発中) |
| wingopt.ls | wingopt | 局所探索(整数。最適性は示さない) | wingopt | 未定(開発中) |
| CBC | COIN-OR | MIP | PuLP | EPL-2.0 |
| CLP | COIN-OR | LP(単体法) | OR-Tools(pywraplp) | EPL-2.0 |
| HiGHS | HiGHS | LP(単体法・内点法・PDLP)・MIP | highspy | MIT |
| GLOP | Google | LP(単体法) | OR-Tools(pywraplp) | Apache-2.0 |
| PDLP | Google | LP(一次法) | OR-Tools(pywraplp) | Apache-2.0 |
| CP-SAT | Google | 制約プログラミング(整数) | OR-Tools(cp_model) | Apache-2.0 |
| SCIP | SCIP | MIP | PySCIPOpt | Apache-2.0 |
| GLPK | GLPK | LP(単体法・内点法)・MIP | このベンチの線形式の層(swiglpk) | GPL-3.0 |

## 問題

| 問題 | 種類 | 解説 |
| --- | --- | --- |
| 箱詰め問題 | 純粋な 0-1 の MIP(辞書式目的) | [bin_packing.md](problems/bin_packing.md) |
| 輸送問題 | LP | [transportation.md](problems/transportation.md) |
| 施設配置問題 | 0-1 と連続の混ざった MIP | [facility_location.md](problems/facility_location.md) |
| 生産計画問題 | LP(疎・期間でつながる・等式が多い) | [production_planning.md](problems/production_planning.md) |
| 配合問題 | LP(制約行列が密) | [blending.md](problems/blending.md) |
| 多次元ナップサック問題 | 純粋な 0-1 の MIP(制約が密で少ない) | [multi_knapsack.md](problems/multi_knapsack.md) |
| 集合被覆問題 | 純粋な 0-1 の MIP(制約が疎) | [set_cover.md](problems/set_cover.md) |
| 一般化割当問題 | 純粋な 0-1 の MIP(割り当ての等式と容量) | [generalized_assignment.md](problems/generalized_assignment.md) |
| ロットサイジング | 0-1 と連続の混ざった MIP(大きな M) | [lot_sizing.md](problems/lot_sizing.md) |
| n クイーン問題 | all_different(列型)と 0-1 の MIP(費用付きなら element) | [n_queens.md](problems/n_queens.md) |
| グラフ彩色問題 | ≠(色型)と 0-1 の MIP(対称性が強い) | [graph_coloring.md](problems/graph_coloring.md) |
| ジョブショップ | no_overlap(区間型)と大きな M の MIP | [job_shop.md](problems/job_shop.md) |
| RCPSP | cumulative(区間型)と時刻添字の MIP | [rcpsp.md](problems/rcpsp.md) |
| シフト計画問題 | 純粋な 0-1 の MIP(割当+候補の多いハード制約・辞書式目的) | [shift_scheduling.md](problems/shift_scheduling.md) |

## 使い方

| コマンド | 内容 |
| --- | --- |
| `just bench` | `configs/` から実験を選んで実行する(`--config` で指定、`--rerun` で解き直し) |
| `just report <実験>` | 結果からレポートの Markdown と図を作る |
| `just docs` / `just docs-serve` | このサイトを作る / 手元で見る(http://127.0.0.1:8000) |
| `just slides <実験>` | レポートをスライド(HTML・PDF)にする |

レポートの規則は [レポートの作り方](reports/README.md) を参照してください。
