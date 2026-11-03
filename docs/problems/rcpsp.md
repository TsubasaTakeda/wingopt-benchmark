# 資源制約付きプロジェクトスケジューリング問題(RCPSP)

作業の前後関係と、作業が使う資源(人・機械・予算など)の容量を守って予定を組み、最後の作業が終わる時刻(makespan)を最小にする問題です。資源ごとの「同時に使う量の合計が容量以下」(cumulative)の伝播の強さが、CP の速さを左右します。

## 実務での例

建物の内装工事の工程表です。「配線 → 壁張り → 塗装」のように前後関係があり、作業ごとに職人の人数と足場の数を使います。職人と足場は同時に使える数に上限があります。前後関係と上限を守り、工事が全て終わる日を最も早くします。

```mermaid
flowchart LR
    a["配線<br/>3 日・職人 2"] --> b["壁張り<br/>4 日・職人 3"]
    a --> c["配管<br/>2 日・職人 2"]
    b --> d["塗装<br/>2 日・職人 2"]
    c --> d
```

この図の読み方:矢印は前後関係です。壁張りと配管は並べて行えますが、職人の上限が 4 人なら同時には行えません(3 + 2 > 4)。

## 問題の定義

| 項目 | 内容 |
| --- | --- |
| 入力 | 作業 $j$ の時間 $p_j$、資源 $k$ の使用量 $r_{jk}$、資源の容量 $R_k$、先行関係 $(i, j)$、時刻の上限 $H$ |
| 出力 | 作業ごとの開始時刻 $s_j$ と makespan $C$ |
| 制約 `precedence` | 作業 $i$ が終わってから、後の作業 $j$ を始める |
| 制約 `resource` | どの時刻でも、動いている作業の使用量の合計は容量以下 |
| 制約 `completion` | どの作業も時刻 0 以降に始まり、$C$ までに終わる |
| 目的項 `makespan` | $C$ |

乱数のインスタンス(ローダー `random`)は PSPLIB(Kolisch ら 1995)に倣います。作業ごとに各資源を確率 `resource_factor`(既定 0.5)で 1〜`max_demand` だけ使います。容量は資源の強さ RS(`strength`、既定 0.3)で $R_k = K_{\min} + \mathrm{RS} (K_{\max} - K_{\min})$ です。$K_{\min}$ は作業 1 つの最大の使用量、$K_{\max}$ は先行関係だけで最も早く始めた予定での使用量の山です。$H$ は、番号の順に資源の空いている最も早い時刻へ置いていった予定の終了で、必ず実行できる上限です。

```mermaid
gantt
    title 予定(小さな例)
    dateFormat X
    axisFormat %s
    section 職人(上限 4)
    配線 2 人 : 0, 3
    壁張り 3 人 : 3, 7
    配管 2 人 : 7, 9
    塗装 2 人 : 9, 11
```

この図の読み方:壁張り(3 人)と配管(2 人)を同時に行うと職人が 5 人になり上限を超えるので、配管は壁張りの後にずらしています。makespan は 11 です。

## 定式化

| 記号 | 意味 |
| --- | --- |
| $J$、$K$ | 作業の集合、資源の集合 |
| $T = \{0, \dots, H-1\}$ | 時刻の添字 |
| $p_j$、$r_{jk}$、$R_k$ | 作業の時間、使用量、容量 |
| $x_{jt} \in \{0, 1\}$ | 時刻添字型:作業 $j$ を時刻 $t$ に始めるなら 1($t \le H - p_j$) |
| $S_j = \sum_t t\, x_{jt}$ | 時刻添字型の開始時刻(式) |
| $s_j \in \{0, \dots, H - p_j\}$ | 区間型の開始時刻(整数) |
| $C \in \{0, \dots, H\}$ | makespan(整数) |

時刻添字型(全モデラー):

$$
\min C \qquad \text{(makespan)}, \qquad \sum_t x_{jt} = 1 \ (j \in J) \qquad \text{(常に入れる)}
$$

$$
S_i + p_i \le S_j \qquad \text{(precedence)}, \qquad S_j + p_j \le C \qquad \text{(completion)}
$$

$$
\sum_{j} r_{jk} \sum_{\tau = t - p_j + 1}^{t} x_{j\tau} \le R_k \ (k \in K,\ t \in T) \qquad \text{(resource)}
$$

区間型(CP-SAT・wingopt):作業 $j$ を区間 $[s_j, s_j + p_j)$ にして、資源 $k$ ごとに $\mathrm{cumulative}$(使う作業の区間、使用量 $r_{jk}$、容量 $R_k$)。先行関係と completion は $s$ の線形の不等式です。

時刻添字型は変数が約 $|J| H$ 個、資源の行が $|K| H$ 本と大きくなりますが、LP 緩和は比較的強い定式化です。区間型は変数が $|J| + 1$ 個だけで、cumulative の伝播(使用量の山・edge finding など)の強さで探す範囲が決まります。

## 定式化ごとの違い

| 定式化 | モデラー | 変数の数 | 制約の形 | 解けるソルバー |
| --- | --- | --- | --- | --- |
| `time_indexed/pulp` | PuLP | 約 $\lvert J \rvert H$ | 線形(上の式そのまま) | CBC |
| `time_indexed/pyscipopt` | PySCIPOpt | 同上 | 線形 | SCIP |
| `time_indexed/cpsat` | CP-SAT | 同上 | 線形 | CP-SAT |
| `time_indexed/wingopt` | wingopt | 同上 | 線形 | `wingopt.mip`・`wingopt.cp`・`wingopt.ls`(`wingopt.lp` は UNSUPPORTED) |
| `time_indexed/highspy` | HiGHS | 同上 | 線形 | HiGHS |
| `time_indexed/ortools` | OR-Tools(pywraplp) | 同上 | 線形 | GLOP・PDLP・CLP はいずれも LP 専用のため UNSUPPORTED |
| `time_indexed/glpk` | GLPK(このベンチの線形式の層) | 同上 | 線形 | GLPK |
| `interval/cpsat` | CP-SAT | $\lvert J \rvert + 1$ | 区間・資源ごとの cumulative | CP-SAT |
| `interval/wingopt` | wingopt | 同上 | 区間・資源ごとの cumulative | `wingopt.cp`・`wingopt.ls`(`wingopt.mip`・`wingopt.lp` は UNSUPPORTED) |
