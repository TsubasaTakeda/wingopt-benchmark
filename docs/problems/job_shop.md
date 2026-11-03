# ジョブショップスケジューリング問題(job shop)

いくつかの仕事が、仕事ごとに決まった順で機械を回ります。1 台の機械は同時に 1 つの作業しかできません。最後の作業が終わる時刻(makespan)を最小にします。機械ごとの「重ならない」(no_overlap)の伝播の強さが、CP の速さを大きく左右します。

## 実務での例

金属部品の加工工場です。部品ごとに「切断 → 穴あけ → 研磨」のように工程の順番が決まっていて、部品によって順番も時間も違います。機械は 1 台ずつで、同時に 2 つの部品は加工できません。全ての部品が仕上がる時刻を最も早くします。

```mermaid
flowchart LR
    j0["部品 0"] --> c0["切断 3"] --> d0["穴あけ 2"] --> p0["研磨 2"]
    j1["部品 1"] --> d1["穴あけ 4"] --> c1["切断 1"] --> p1["研磨 3"]
```

この図の読み方:部品ごとに左から右の順に工程を行います。同じ機械(例えば切断)の作業どうしは、時間が重ならないように並べます。

## 問題の定義

| 項目 | 内容 |
| --- | --- |
| 入力 | 作業 $(j, k)$(仕事 $j$ の $k$ 番目)の機械 $m_{jk}$ と時間 $p_{jk}$(1 以上の整数) |
| 出力 | 作業ごとの開始時刻 $s_{jk}$ と makespan $C$ |
| 制約 `precedence` | 仕事の中では作業を順番どおりに行う |
| 制約 `no_overlap` | 同じ機械の作業は時間が重ならない |
| 制約 `completion` | どの作業も時刻 0 以降に始まり、$C$ までに終わる |
| 目的項 `makespan` | $C$ |

乱数のインスタンス(ローダー `random`)は Taillard(1993)に倣い、どの仕事も全ての機械を 1 回ずつ、仕事ごとに乱数で並べた順に回ります。作業の時間は 1〜`max_duration`(既定 99)の一様乱数です。

```mermaid
gantt
    title 機械ごとの予定(小さな例)
    dateFormat X
    axisFormat %s
    section 切断
    部品 0 : 0, 3
    部品 1 : 4, 5
    section 穴あけ
    部品 1 : 0, 4
    部品 0 : 4, 6
    section 研磨
    部品 0 : 6, 8
    部品 1 : 8, 11
```

この図の読み方:行が機械、棒が作業です。同じ行の棒は重ならず、部品ごとの順番(部品 0 は切断 → 穴あけ → 研磨)も守っています。makespan は 11 です。

## 定式化

| 記号 | 意味 |
| --- | --- |
| $O$ | 作業 $(j, k)$ の集合 |
| $P$ | 同じ機械で行う作業の組 $(a, b)$ の集合 |
| $p_a$ | 作業 $a$ の時間 |
| $H = \sum_a p_a$ | 時刻の上限(大きな M にも使う) |
| $s_a \in \{0, \dots, H - p_a\}$ | 作業 $a$ の開始時刻(整数) |
| $y_{ab} \in \{0, 1\}$ | 選言型:$a$ を $b$ より先に行うなら 1 |
| $C \in \{0, \dots, H\}$ | makespan(整数) |

$$
\min C \qquad \text{(makespan)}
$$

$$
s_{jk} + p_{jk} \le s_{j,k+1} \qquad \text{(precedence)}, \qquad
s_a + p_a \le C \ (a \in O) \qquad \text{(completion)}
$$

選言型(全モデラー)の no_overlap:

$$
s_a + p_a \le s_b + H (1 - y_{ab}), \qquad s_b + p_b \le s_a + H y_{ab} \qquad ((a, b) \in P)
$$

区間型(CP-SAT・wingopt)の no_overlap:作業 $a$ を区間 $[s_a, s_a + p_a)$ にして、機械ごとに $\mathrm{no\_overlap}$(その機械の作業の区間)。

選言型は組ごとに 0-1 変数 1 つと大きな M の行 2 本を持ち、LP 緩和は $y = 1/2$ でほぼ何も言わない弱い緩和です。区間型は順序の変数を持たず、伝播(edge finding など)の強さで探す範囲が決まります。

## 定式化ごとの違い

| 定式化 | モデラー | 変数の数 | 制約の形 | 解けるソルバー |
| --- | --- | --- | --- | --- |
| `disjunctive/pulp` | PuLP | $\lvert O \rvert + \lvert P \rvert + 1$ | 線形(大きな M) | CBC |
| `disjunctive/pyscipopt` | PySCIPOpt | 同上 | 線形 | SCIP |
| `disjunctive/cpsat` | CP-SAT | 同上 | 線形 | CP-SAT |
| `disjunctive/wingopt` | wingopt | 同上 | 線形 | `wingopt.mip`・`wingopt.cp`・`wingopt.ls`(`wingopt.lp` は UNSUPPORTED) |
| `disjunctive/highspy` | HiGHS | 同上 | 線形 | HiGHS |
| `disjunctive/ortools` | OR-Tools(pywraplp) | 同上 | 線形 | GLOP・PDLP・CLP はいずれも LP 専用のため UNSUPPORTED |
| `disjunctive/glpk` | GLPK(このベンチの線形式の層) | 同上 | 線形 | GLPK |
| `interval/cpsat` | CP-SAT | $\lvert O \rvert + 1$ | 区間・機械ごとの no_overlap | CP-SAT |
| `interval/wingopt` | wingopt | 同上 | 区間・機械ごとの no_overlap | `wingopt.cp`・`wingopt.ls`(`wingopt.mip`・`wingopt.lp` は UNSUPPORTED) |
