# n クイーン問題(n-queens)

n × n の盤に n 個のクイーンを、どの 2 つも同じ行・同じ列・同じ斜めに並ばないように置く問題です。マスごとに置く費用を付けると、置き方の中で費用の合計が最小のものを探す問題になります。制約は全て「値が全て違う」(all_different)で書けるので、CP の伝播と変数の選び方、局所探索の規模の伸びがよく見えます。

## 実務での例

検査機器を n 台、n 本の通路と n 列の棚の格子に 1 台ずつ配置する場面です。電波の干渉を避けるため、同じ通路・同じ棚の列・斜めの見通しの線上には 2 台を置けません。設置する場所ごとに配線の工事費が違い、干渉しない配置の中で工事費の合計を最小にします。

```mermaid
flowchart LR
    a["通路 0<br/>棚 1 に設置"] --- b["通路 1<br/>棚 3 に設置"]
    b --- c["通路 2<br/>棚 0 に設置"]
    c --- d["通路 3<br/>棚 2 に設置"]
```

この図の読み方:通路ごとに 1 台ずつ、棚の列が全て違い、隣の通路どうしで棚の列が 1 つずれただけ(斜め)にならないように置いた 4 台の例です。

## 問題の定義

| 項目 | 内容 |
| --- | --- |
| 入力 | 盤の大きさ $n$、マス $(i, j)$ に置く費用 $c_{ij}$(0 以上の整数) |
| 出力 | 行ごとのクイーンの列 $q_i$ |
| 制約 `column` | どの列にもちょうど 1 つ(列が全て違う) |
| 制約 `diagonal` | どの斜めの線にも高々 1 つ |
| 目的項 `placement_cost` | 置いたマスの費用の合計 $\sum_i c_{i q_i}$ |

行に 1 つずつ置くことは、出力の形(行ごとの列)で表します。乱数のインスタンス(ローダー `random`)は、費用をマスごとに 0〜`max_cost` の一様乱数にします。`max_cost` = 0(既定)なら費用は全て 0 で、置き方を 1 つ見つける問題になります。

```mermaid
flowchart TB
    q0["行 0:列 1"] --> col["列が全て違う<br/>all_different(q)"]
    q1["行 1:列 3"] --> col
    q0 --> d1["右下がりの斜め<br/>all_different(q_i − i)"]
    q1 --> d1
    q0 --> d2["左下がりの斜め<br/>all_different(q_i + i)"]
    q1 --> d2
```

この図の読み方:行ごとの列 $q_i$ の 3 通りの組み合わせ(そのまま・$-i$・$+i$)が、それぞれ全て違う値になれば、どの 2 つも取り合いません。

## 定式化

| 記号 | 意味 |
| --- | --- |
| $N = \{0, \dots, n-1\}$ | 行・列の添字 |
| $\mathcal{D}$ | 2 マス以上ある斜めの線(右下がり $i - j$ 一定、左下がり $i + j$ 一定)の集合 |
| $c_{ij}$ | マス $(i, j)$ の費用 |
| $x_{ij} \in \{0, 1\}$ | 0-1 型:マス $(i, j)$ に置くなら 1 |
| $q_i \in N$ | 列型:行 $i$ のクイーンの列(整数) |

0-1 型(全モデラー):

$$
\min \sum_{i, j} c_{ij} x_{ij} \qquad \text{(placement\_cost)}
$$

$$
\sum_j x_{ij} = 1 \ (i \in N) \qquad \text{(行に 1 つ。常に入れる)}
$$

$$
\sum_i x_{ij} = 1 \ (j \in N) \qquad \text{(column)}, \qquad
\sum_{(i,j) \in D} x_{ij} \le 1 \ (D \in \mathcal{D}) \qquad \text{(diagonal)}
$$

列型(CP-SAT・wingopt):

$$
\min \sum_i c_{i q_i} \qquad \text{(placement\_cost。行ごとに element で } c_{i q_i} \text{ を取り出す)}
$$

$$
\mathrm{all\_different}(q_0, \dots, q_{n-1}) \qquad \text{(column)}
$$

$$
\mathrm{all\_different}(q_i + i) ,\quad \mathrm{all\_different}(q_i - i) \qquad \text{(diagonal)}
$$

0-1 型は変数が $n^2$ 個、制約が約 $6n$ 本で、LP 緩和は「全てのマスに $1/n$」のような分数の解になります。列型は変数が $n$ 個、制約は all_different の 3 本だけで、伝播で取りうる値を減らしながら探します。費用が全て 0 のとき、列型は element を足さずに目的を定数 0 にします。

## 定式化ごとの違い

| 定式化 | モデラー | 変数の数 | 制約の形 | 解けるソルバー |
| --- | --- | --- | --- | --- |
| `binary/pulp` | PuLP | $n^2$ | 線形(上の式そのまま) | CBC |
| `binary/pyscipopt` | PySCIPOpt | 同上 | 線形 | SCIP |
| `binary/cpsat` | CP-SAT | 同上 | 線形 | CP-SAT |
| `binary/wingopt` | wingopt | 同上 | 行と列は行列の等式 1 本ずつ、斜めは線ごと | `wingopt.mip`・`wingopt.cp`・`wingopt.ls`(`wingopt.lp` は 0-1 変数を扱えず UNSUPPORTED) |
| `binary/highspy` | HiGHS | 同上 | 線形 | HiGHS |
| `binary/ortools` | OR-Tools(pywraplp) | 同上 | 線形 | GLOP・PDLP・CLP はいずれも LP 専用のため UNSUPPORTED |
| `binary/glpk` | GLPK(このベンチの線形式の層) | 同上 | 線形 | GLPK |
| `column/cpsat` | CP-SAT | $n$(費用があれば $+n$) | all_different 3 本・element | CP-SAT |
| `column/wingopt` | wingopt | 同上 | all_different 3 本・element | `wingopt.cp`・`wingopt.ls`(`wingopt.mip`・`wingopt.lp` は大域制約を扱えず UNSUPPORTED) |
