# 多期間の生産計画(production planning)

季節で揺れる需要に対して、製品ごと・期間ごとに作る量と持ち越す在庫を決め、生産費・在庫費・欠品費の合計を最小にする問題です。在庫の釣り合いの等式が期間をまたいでつながる(階段状の構造)LP で、係数は小数で大きさの桁が製品ごとに違います。行の数が多いので、単体法の 1 反復の重さの差が出ます。

## 実務での例

食品メーカーが、来年 1 年分の週ごとの生産計画を立てる場面です。夏に売れる製品は、ラインの能力(資源の容量)を超える需要の山が来る前に作り溜めて、在庫で持ち越します。作り溜めると在庫費がかかり、間に合わなければ欠品(販売機会の損失)になります。

```mermaid
flowchart LR
    cap["資源の容量<br/>(ライン・人手)"] --> prod["期間 t の生産 x"]
    prev["前期の在庫 s(t−1)"] --> stock["在庫の釣り合い"]
    prod --> stock
    short["欠品 u"] --> stock
    stock --> demand["期間 t の需要 d"]
    stock --> next["今期の在庫 s(t) → 次の期間へ"]
```

この図の読み方:各期間で「前期の在庫 + 生産 + 欠品 = 需要 + 今期の在庫」が成り立つように量を決めます。生産は資源の容量に縛られ、今期の在庫が次の期間に持ち越されます。

## 問題の定義

| 項目 | 内容 |
| --- | --- |
| 入力 | 製品 $p$ の期間 $t$ の需要 $d_{pt}$、1 単位の生産費 $c_p$・在庫費 $h_p$・欠品費 $b_p$、資源 $r$ の使用量 $a_{rp}$ と容量 $C_{rt}$ |
| 出力 | 製品・期間ごとの生産量・期末在庫・欠品量 |
| 制約 `balance` | 前期の在庫 + 生産 + 欠品 − 今期の在庫 = 需要(等式) |
| 制約 `capacity` | 資源ごと・期間ごとの使用量は容量以下 |
| 目的項 `production_cost` | 生産費の合計 |
| 目的項 `holding_cost` | 在庫費の合計 |
| 目的項 `shortage_cost` | 欠品費の合計 |

既定の目的は 3 つの目的項の和です。乱数のインスタンス(ローダー `random`)は、需要を季節で揺らし(山の位置は製品ごとに違う)、資源の容量を平均の使用量の 1.1 倍(`capacity_ratio`)にします。製品ごとの需要の大きさは 2 桁の幅でばらつきます(`scale_decades`)。欠品を許すので必ず実行可能です。

小さな例の解(製品ごとに作った期間。棒の数字は需要に対する生産の割合で、1 を超える期間は作り溜め):

```mermaid
gantt
    title 製品ごとの生産(横軸は期間)
    dateFormat X
    axisFormat %s
    section 製品 0
    1.0 : 0, 1
    1.4 : 1, 2
    1.4 : 2, 3
    0.6 : 3, 4
    section 製品 1
    1.0 : 0, 1
    1.0 : 1, 2
    1.2 : 2, 3
```

この図の読み方:行が製品、棒が生産した期間です。製品 0 は期間 1・2 に需要より多く作り(1.4)、期間 3 の山で不足する分を在庫で賄っています。

## 定式化

| 記号 | 意味 |
| --- | --- |
| $P$, $T$, $R$ | 製品・期間・資源の集合 |
| $d_{pt}$ | 製品 $p$ の期間 $t$ の需要 |
| $c_p$, $h_p$, $b_p$ | 製品 $p$ の 1 単位の生産費・在庫費(1 期間)・欠品費 |
| $a_{rp}$ | 製品 $p$ を 1 単位作るときの資源 $r$ の使用量 |
| $C_{rt}$ | 資源 $r$ の期間 $t$ の容量 |
| $x_{pt} \ge 0$ | 製品 $p$ の期間 $t$ の生産量(連続変数) |
| $s_{pt} \ge 0$ | 製品 $p$ の期間 $t$ の期末在庫(連続変数。$s_{p,-1} = 0$) |
| $u_{pt} \ge 0$ | 製品 $p$ の期間 $t$ の欠品量(連続変数) |

$$
\min \ \sum_{p \in P} \sum_{t \in T} \left( c_p x_{pt} + h_p s_{pt} + b_p u_{pt} \right)
\qquad \text{(production\_cost + holding\_cost + shortage\_cost)}
$$

$$
s_{p,t-1} + x_{pt} + u_{pt} - s_{pt} = d_{pt} \quad (p \in P, t \in T) \qquad \text{(balance)}
$$

$$
\sum_{p \in P} a_{rp} x_{pt} \le C_{rt} \quad (r \in R, t \in T) \qquad \text{(capacity)}
$$

変数は $3 \lvert P \rvert \lvert T \rvert$ 個、制約は $\lvert P \rvert \lvert T \rvert + \lvert R \rvert \lvert T \rvert$ 本です。輸送問題と違って行の数が変数の数の 1/3 程度と多く、等式が多いので、単体法は基底(行の数の大きさの正方行列)の扱いの効率で差がつきます。

## 定式化ごとの違い

| 定式化 | モデラー | 制約の形 | 解けるソルバー |
| --- | --- | --- | --- |
| `inventory/pulp` | PuLP | 線形(上の式そのまま) | CBC |
| `inventory/pyscipopt` | PySCIPOpt | 線形 | SCIP |
| `inventory/wingopt` | wingopt | 釣り合いは期間ごとの配列の等式、容量は行列の不等式 $A x \le C$ を 1 つ | `wingopt.lp`・`wingopt.mip` |
| `inventory/highspy` | HiGHS | 線形 | HiGHS |
| `inventory/ortools` | OR-Tools(pywraplp) | 線形 | GLOP・PDLP・CLP |
| `inventory/glpk` | GLPK(このベンチの線形式の層) | 線形 | GLPK |
| `inventory/cpsat` | CP-SAT | — | 表せない(連続変数と小数の係数を扱えないため UNSUPPORTED) |
