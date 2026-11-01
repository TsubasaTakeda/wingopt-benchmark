# 箱詰め問題(bin packing)

大きさの違う品物を、同じ容量の箱にできるだけ少ない数で詰める問題です。

## 実務での例

倉庫の出荷で、注文の品物を同じ大きさの段ボール(またはトラック・パレット)に詰めるとき、使う箱の数を最小にしたい場面です。箱の数がそのまま資材費と運賃になります。箱の数が同じなら、最も重い箱を軽くして(積載量をならして)荷崩れを防ぎます。

```mermaid
flowchart LR
    orders["注文の品物<br/>(大きさがばらばら)"] --> pack["詰め方を決める"]
    pack --> b1["箱 1"]
    pack --> b2["箱 2"]
    pack --> b3["箱 3"]
    b1 --> truck["出荷<br/>(箱の数 = 費用)"]
    b2 --> truck
    b3 --> truck
```

この図の読み方:ばらばらの大きさの品物を、容量の決まった箱に振り分けます。使った箱の数が費用になります。

## 問題の定義

| 項目 | 内容 |
| --- | --- |
| 入力 | 品物 $i$ の大きさ $s_i$、箱の容量 $C$、使ってよい箱の数 $B$ |
| 出力 | 品物ごとに入れる箱 |
| 制約 `item_is_assigned` | どの品物も、ちょうど 1 つの箱に入れる |
| 制約 `capacity` | 箱に入れた大きさの合計は容量 $C$ 以下 |
| 目的項 `num_bins` | 使った箱の数(最小化) |
| 目的項 `max_load` | 最も重い箱の積載量(最小化。箱の数を決めた後の 2 番目の目的に使う) |

小さな例:容量 $C = 10$、品物の大きさ $(6, 5, 4, 3, 2)$ の最適解は箱 2 つです。

```mermaid
gantt
    title 容量 10 の箱 2 つに 5 つの品物を詰めた解(横軸は積載量)
    dateFormat X
    axisFormat %s
    section 箱 0
    品物 0(6) : 0, 6
    品物 2(4) : 6, 10
    section 箱 1
    品物 1(5) : 0, 5
    品物 3(3) : 5, 8
    品物 4(2) : 8, 10
```

この図の読み方:行が箱、棒が品物で、棒の長さが品物の大きさです。どちらの箱も容量 10 をちょうど使い切っています。

## 定式化

| 記号 | 意味 |
| --- | --- |
| $I$ | 品物の集合 |
| $K = \{0, \dots, B-1\}$ | 箱の集合($B$ は First Fit Decreasing で詰めた箱の数) |
| $s_i$ | 品物 $i$ の大きさ |
| $C$ | 箱の容量 |
| $x_{ib} \in \{0, 1\}$ | 品物 $i$ を箱 $b$ に入れるなら 1 |
| $y_b \in \{0, 1\}$ | 箱 $b$ を使うなら 1 |
| $L \ge 0$ | 最も重い箱の積載量(`max_load` を使うときだけ) |

制約:

$$
\sum_{b \in K} x_{ib} = 1 \quad (i \in I) \qquad \text{(item\_is\_assigned)}
$$

$$
\sum_{i \in I} s_i x_{ib} \le C y_b \quad (b \in K) \qquad \text{(capacity)}
$$

構造の制約(常に入れる。$y_b$ を「箱を使う」の意味に保ち、同じ解の並べ替えを除く):

$$
x_{ib} \le y_b, \qquad y_b \le \sum_{i \in I} x_{ib}, \qquad y_b \ge y_{b+1}
$$

目的項:

$$
\text{num\_bins} = \sum_{b \in K} y_b, \qquad
\text{max\_load} = L, \quad L \ge \sum_{i \in I} s_i x_{ib} \ (b \in K)
$$

## 定式化ごとの違い

| 定式化 | モデラー | 変数の数 | 制約の形 | 探索ログ |
| --- | --- | --- | --- | --- |
| `assignment/pulp` | PuLP(CBC) | $\lvert I \rvert B + B$ | 線形(上の式そのまま) | CBC のログを解析 |
| `assignment/pyscipopt` | PySCIPOpt(SCIP) | $\lvert I \rvert B + B$ | 線形(上の式そのまま) | イベントハンドラ |
| `assignment/cpsat` | CP-SAT | $\lvert I \rvert B + B$ | 線形(整数の係数)。`item_is_assigned` は `add_exactly_one` | 解と限界のコールバック |
| `assignment/wingopt` | wingopt | $\lvert I \rvert B + B$ | 線形。積載量は行列積 $s^\top x$ | `Log.events`(`wingopt.lp` は 0-1 変数を扱えず UNSUPPORTED) |
| `assignment/highspy` | HiGHS | $\lvert I \rvert B + B$ | 線形(上の式そのまま) | 改善解のコールバック |
| `assignment/ortools` | OR-Tools(pywraplp) | $\lvert I \rvert B + B$ | 線形(上の式そのまま) | GLOP・PDLP・CLP はいずれも LP 専用のため UNSUPPORTED |
| `assignment/glpk` | GLPK(このベンチの線形式の層) | $\lvert I \rvert B + B$ | 線形(上の式そのまま) | 取れない(GLPK に Python のコールバックが無い) |

辞書式目的(`num_bins` → `max_load`)は、どの方式も上のレベルの目的値を制約で固定して 1 レベルずつ解きます。wingopt はモデルを作り直すため、レベルごとに構築の時間がかかります。
