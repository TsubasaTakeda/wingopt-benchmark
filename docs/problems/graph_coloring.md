# グラフ彩色問題(graph coloring)

グラフの頂点に色を塗り、辺で結ばれた 2 つの頂点は違う色にする問題です。使う色の数を最小にします。色の名前を入れ替えても同じ塗り方になる「対称性」が強く、MIP では限界が上がりにくく、CP では目的の上限の締め方と対称性の除去が効きます。

## 実務での例

試験の時間割を作る場面です。科目を頂点、同じ学生が受ける 2 科目を辺で結び、色を試験の時間帯とします。辺で結ばれた科目は同じ時間帯にできません。時間帯の数(色の数)を最小にすると、試験の期間が最も短くなります。

```mermaid
flowchart LR
    a["数学<br/>時間帯 0"] --- b["物理<br/>時間帯 1"]
    b --- c["化学<br/>時間帯 0"]
    a --- d["英語<br/>時間帯 2"]
    b --- d
```

この図の読み方:線で結ばれた科目は同じ学生が受けるので、違う時間帯にします。数学と化学は結ばれていないので、同じ時間帯 0 にできます。

## 問題の定義

| 項目 | 内容 |
| --- | --- |
| 入力 | 頂点の数、辺 $(u, v)$ の一覧、使ってよい色の数 $K$(貪欲法で塗れた色の数) |
| 出力 | 頂点ごとの色 $c_v$ と、色の数 $k$(どの頂点の色も $k$ 未満) |
| 制約 `adjacent_differ` | 辺の両端は違う色 |
| 制約 `color_limit` | どの頂点の色も 0〜$k - 1$、$k \le K$ |
| 目的項 `num_colors` | 色の数 $k$ |

乱数のインスタンス(ローダー `random`)は Erdős–Rényi のグラフ $G(n, p)$ です。頂点の組ごとに確率 `density`(既定 0.3)で辺を張ります(DIMACS の DSJC と同じ作り方)。$K$ は次数の大きい順に貪欲に塗ったときの色の数です。

```mermaid
flowchart LR
    v["頂点 v の色 c_v"] --> differ["辺 (u, v) ごとに c_u ≠ c_v"]
    v --> limit["c_v + 1 ≤ k"]
    limit --> obj["min k"]
```

この図の読み方:色の数 $k$ はどの頂点の色よりも大きく、$k$ を小さくするほど、辺の両端を違う色にする制約が厳しくなります。

## 定式化

| 記号 | 意味 |
| --- | --- |
| $V$、$E$ | 頂点の集合、辺の集合 |
| $C = \{0, \dots, K-1\}$ | 色の添字 |
| $x_{vc} \in \{0, 1\}$ | 割り当て型:頂点 $v$ を色 $c$ で塗るなら 1 |
| $w_c \in \{0, 1\}$ | 割り当て型:色 $c$ を使うなら 1 |
| $c_v \in C$、$k \in \{1, \dots, K\}$ | 色型:頂点 $v$ の色、色の数(整数) |

割り当て型(全モデラー):

$$
\min \sum_{c} w_c \qquad \text{(num\_colors)}
$$

$$
\sum_c x_{vc} = 1 \ (v \in V), \qquad w_c \ge w_{c+1}, \qquad x_{00} = 1 \qquad \text{(常に入れる。後の 2 つは対称性の除去)}
$$

$$
x_{uc} + x_{vc} \le 1 \ ((u, v) \in E,\ c \in C) \qquad \text{(adjacent\_differ)}
$$

$$
x_{vc} \le w_c \ (v \in V,\ c \in C) \qquad \text{(color\_limit。} w \text{ の順序と合わせて、色は } \textstyle\sum_c w_c \text{ 未満)}
$$

色型(CP-SAT・wingopt):

$$
\min k, \qquad c_0 = 0 \ \text{(対称性の除去)}, \qquad c_u \ne c_v \ ((u, v) \in E) \ \text{(adjacent\_differ)}, \qquad c_v + 1 \le k \ \text{(color\_limit)}
$$

割り当て型は変数が $|V| K + K$ 個、隣の制約が $|E| K$ 本です。LP 緩和は全ての頂点を色 0 と 1 に半分ずつ塗れば満たせるので、限界は 2 前後に留まります。色型は $c_u \ne c_v$ を、CP-SAT は ≠、wingopt は 2 つの式の all_different で書きます。

## 定式化ごとの違い

| 定式化 | モデラー | 変数の数 | 制約の形 | 解けるソルバー |
| --- | --- | --- | --- | --- |
| `assignment/pulp` | PuLP | $\lvert V \rvert K + K$ | 線形(上の式そのまま) | CBC |
| `assignment/pyscipopt` | PySCIPOpt | 同上 | 線形 | SCIP |
| `assignment/cpsat` | CP-SAT | 同上 | 線形 | CP-SAT |
| `assignment/wingopt` | wingopt | 同上 | 頂点ごとの 1 色と色の使用は行列の制約 1 本ずつ、隣は辺ごとに色の数の本数 | `wingopt.mip`・`wingopt.cp`・`wingopt.ls`(`wingopt.lp` は UNSUPPORTED) |
| `assignment/highspy` | HiGHS | 同上 | 線形 | HiGHS |
| `assignment/ortools` | OR-Tools(pywraplp) | 同上 | 線形 | GLOP・PDLP・CLP はいずれも LP 専用のため UNSUPPORTED |
| `assignment/glpk` | GLPK(このベンチの線形式の層) | 同上 | 線形 | GLPK |
| `color/cpsat` | CP-SAT | $\lvert V \rvert + 1$ | 辺ごとの ≠ | CP-SAT |
| `color/wingopt` | wingopt | 同上 | 辺ごとの all_different(2 つの式) | `wingopt.cp`・`wingopt.ls`(`wingopt.mip`・`wingopt.lp` は大域制約を扱えず UNSUPPORTED) |
