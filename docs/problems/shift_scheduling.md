# シフト計画問題(shift scheduling)

対象期間の日ごとに、メンバーをシフト種別(または「休み」)にちょうど 1 つ割り当てて、役職ごとの必要人数を満たしながら、人件費や希望の反映度といった目的を最適化する問題です。割当の等式はどの問題でも同じ形ですが、連勤の上限・休息間隔・NG ペア・公平性など、現場でよく効く制約・目的項の**候補が多く、どれを有効にするかを実行時(YAML の `variants`)で選ぶ**点がこの問題の特徴です。定式化そのものは一般化割当問題に近い単純な 0-1 の等式・不等式なので、候補が増えたときに探索の速さがどれだけ落ちるかを見るのに向いています。

## 実務での例

飲食店や介護施設で、1 か月分のシフト表を作る場面です。メンバーは日ごとに○(出勤可)・△(できれば避けたい)・×(出勤不可)で希望を出し、店側は役職(リーダー・スタッフなど)ごとに必要な人数と、シフト種別(早番・遅番など)を決めます。

```mermaid
flowchart LR
    pref["希望(日ごとに○/△/×)<br/>鈴木:11/5 ×・11/8 △"] --> plan["シフト計画"]
    req["役職ごとの必要人数<br/>リーダー 1・スタッフ 2"] --> plan
    shift["シフト種別<br/>早番・遅番・休み"] --> plan
    rule["連勤上限・NG ペアなど<br/>(有効にする候補を選ぶ)"] --> plan
    plan --> out["日ごとの割当<br/>(誰が・どのシフトか)"]
```

この図の読み方:希望・必要人数・シフト種別は必ず使う入力、連勤上限などの制約は候補の中から実行時に選んで使う入力です。出力は、メンバー × 日のマス 1 つずつに入るシフト種別(または休み)です。

## 問題の定義

| 項目 | 内容 |
| --- | --- |
| 入力 | メンバー $i$ の役職 $\mathrm{role}(i)$・時給 $\mathrm{wage}(i)$・日ごとの希望 $a(i,d) \in \{○, △, ×\}$、役職 $r$ の日 $d$ ごとの必要人数 $\mathrm{req}(r,d)$、シフト種別ごとの時間 $\mathrm{dur}(s)$ |
| 出力 | メンバー・日ごとに割り当てたシフト種別(休みを含む) |
| 制約 `one_assignment`(常に入れる) | どのメンバーも、どの日も、シフト種別(休みを含む)のちょうど 1 つに割り当てる |
| 制約の候補(ハード、既定の構成は下表) | 必要人数・出勤不可の遵守・NG ペア・連勤上限・最低休日数・勤務間インターバル・月間勤務日数レンジ・確定済みシフトの固定 |
| 目的項の候補(重み付きで合算、既定の構成は下表) | 人件費・希望違反・公平性・望ましくないパターン・推奨ペア・過剰人員・変更量 |

### ハード制約の候補

| ID | 内容 | 既定 |
| --- | --- | --- |
| `coverage` | 役職 $r$ の日 $d$ の出勤者数は $\mathrm{req}(r,d)$ 以上(必須役職の最低配置もこの特殊形として表せる) | 有効 |
| `unavailable` | 希望が×の日は出勤させない | 有効 |
| `forbidden_pair` | 指定したメンバーの組を同じ日に配置しない | 任意 |
| `max_consecutive_work` | 連続勤務日数の上限 | 任意 |
| `min_rest_days` | 月内の最低休日数 | 任意 |
| `rest_interval` | 指定したシフトの遷移(例:遅番の翌日に早番)を禁止 | 任意 |
| `monthly_work_range` | 月間の勤務日数の上限・下限(雇用形態に基づく) | 任意 |
| `locked_assignment` | リプラン時に、確定済みの割当を固定する | 任意 |

### 目的項の候補

| ID | 内容 | 既定 |
| --- | --- | --- |
| `labor_cost` | 人件費(時給 × 勤務時間の合計) | 有効 |
| `preference_violation` | △希望の日に出勤させた回数(運用によっては×も重みを上げてここに含める) | 有効 |
| `fairness_workload` | メンバー間の出勤日数の最大・最小の差 | 任意 |
| `fairness_shift_type` | 指定したシフト種別(例:夜勤)の割当回数の最大・最小の差 | 任意 |
| `pattern_penalty` | 単発勤務(前後が休み)・単発休み(前後が出勤)の回数(初日と最終日は数えない) | 任意 |
| `preferred_pair` | 指定したメンバーの組が別々の日に配置された回数(新人と教育担当など) | 任意 |
| `overstaffing_penalty` | 必要人数を超えて配置した人数の合計 | 任意 |
| `schedule_deviation` | 確定済みシフトからの変更回数(リプラン時) | 任意 |

乱数のインスタンス(ローダー `random`)は、メンバー数・対象日数・役職数・シフト種別数のほかに、需給の**タイトネス**と、NG ペア・連勤上限などの**制約密度**をパラメータにします。時給・勤務時間・必要人数は全て整数にし、CP-SAT でも同じ問題を解けるようにします。

ローダーは、全てのハード制約の候補を満たす**基準のシフト表**を先に作り(日ごとにメンバーを乱数の順に見て、出勤不可・連勤上限・NG ペア・禁止する並び・勤務日数の上限に触れない限り出勤させる)、必要人数をその出勤者数の tightness 倍(切り捨て)にします。そのため、どの候補を有効にしても基準の表が実行可能解になります。基準の表は、リプランの確定済みシフト $x^0$(`locked_assignment`・`schedule_deviation`)にも使います。

| パラメータ | 既定 | 意味 |
| --- | --- | --- |
| `num_members`・`num_days` | (必須) | メンバー数・対象日数 |
| `num_roles`・`num_shift_types` | 2・2 | 役職の数(役職 0 はリーダーで時給が高い)・休みを除くシフト種別の数(番号が大きいほど遅い時間帯) |
| `tightness` | 0.9 | 必要人数 ÷ 基準のシフト表の出勤者数(0 より大きく 1 以下。1 なら基準と同じ人数が要る) |
| `avoid_rate`・`unavailable_rate` | 0.15・0.1 | 希望が△・×になる割合 |
| `forbidden_pair_rate`・`preferred_pair_rate` | 0.05・0.05 | メンバーの組のうち NG ペア・推奨ペアにする割合 |
| `max_consecutive_work`・`min_rest_days` | 5・日数の 1/4 | 連勤上限 $M$・最低休日数 $L$ |
| `part_time_rate` | 0.3 | パート(勤務日数の上限 $W^{\max}_i$ が日数の半分)の割合。$W^{\min}_i$ は基準の表の勤務日数の半分 |
| `locked_rate` | 0.1 | 確定済みのシフトに固定するマスの割合 |

禁止する遷移(`rest_interval`)は「遅い時間帯のシフトの翌日に、それより早いシフト」の全ての組、公平性を揃えるシフト種別(`fairness_shift_type`)は最も遅い時間帯のシフトです。

```mermaid
gantt
    title シフト表の例(3 名・5 日)
    dateFormat X
    axisFormat %d 日
    section 山田(リーダー)
    早番 : 0, 1
    早番 : 1, 2
    休み : 2, 3
    遅番 : 3, 4
    遅番 : 4, 5
    section 鈴木(スタッフ)
    休み : 0, 1
    早番 : 1, 2
    早番 : 2, 3
    早番 : 3, 4
    休み : 4, 5
    section 佐藤(スタッフ、希望×が 3 日目)
    遅番 : 0, 1
    遅番 : 1, 2
    休み : 2, 3
    早番 : 3, 4
    遅番 : 4, 5
```

この図の読み方:行がメンバー、棒がその日に割り当てたシフト種別です。佐藤は 3 日目に希望×を出しているため休みになっています。

## 定式化

| 記号 | 意味 |
| --- | --- |
| $I$、$D$、$R$ | メンバーの集合、対象日の集合、役職の集合 |
| $S$ | シフト種別の集合(休み $s_0$ を含む) |
| $\mathrm{role}(i) \in R$ | メンバー $i$ の役職 |
| $\mathrm{wage}(i)$、$\mathrm{dur}(s)$ | メンバー $i$ の時給、シフト種別 $s$ の勤務時間($\mathrm{dur}(s_0) = 0$) |
| $\mathrm{req}(r,d)$ | 役職 $r$ の日 $d$ の必要人数 |
| $a(i,d) \in \{○, △, ×\}$ | メンバー $i$ の日 $d$ の希望 |
| $x_{ids} \in \{0, 1\}$ | メンバー $i$ が日 $d$ にシフト種別 $s$ をするなら 1 |
| $\mathrm{work}_{id} = \sum_{s \in S \setminus \{s_0\}} x_{ids}$ | メンバー $i$ が日 $d$ に出勤するなら 1(式) |

$$
\sum_{s \in S} x_{ids} = 1 \quad (i \in I,\ d \in D) \qquad \text{(one\_assignment、常に入れる)}
$$

### ハード制約の候補の式

$$
\sum_{i:\ \mathrm{role}(i) = r} \mathrm{work}_{id} \ge \mathrm{req}(r,d) \quad (r \in R,\ d \in D) \qquad \text{(coverage)}
$$

役職 × シフト種別単位で必要人数を決めたい場合は、$\mathrm{work}_{id}$ の代わりに対象のシフト種別の $x_{ids}$ だけを足した同じ形の式にします。

$$
\mathrm{work}_{id} = 0 \quad (i \in I,\ d \in D:\ a(i,d) = × ) \qquad \text{(unavailable)}
$$

$$
\mathrm{work}_{id} + \mathrm{work}_{i'd} \le 1 \quad ((i,i') \in \mathrm{NG},\ d \in D) \qquad \text{(forbidden\_pair)}
$$

$$
\sum_{d'=d}^{d+M} \mathrm{work}_{id'} \le M \quad (i \in I,\ [d, d+M] \subseteq D) \qquad \text{(max\_consecutive\_work、連勤上限 $M$)}
$$

$$
\sum_{d \in D} (1 - \mathrm{work}_{id}) \ge L \quad (i \in I) \qquad \text{(min\_rest\_days、最低休日数 $L$)}
$$

$$
x_{ids} + x_{i,d+1,s'} \le 1 \quad (i \in I,\ (s,s') \in \mathrm{禁止遷移}) \qquad \text{(rest\_interval)}
$$

$$
W^{\min}_i \le \sum_{d \in D} \mathrm{work}_{id} \le W^{\max}_i \quad (i \in I) \qquad \text{(monthly\_work\_range)}
$$

$$
x_{ids} = x^0_{ids} \quad ((i,d) \in \mathrm{Locked},\ s \in S) \qquad \text{(locked\_assignment、確定済みシフト $x^0$)}
$$

### 目的項の候補の式

$$
\sum_{i,d,s} \mathrm{wage}(i)\, \mathrm{dur}(s)\, x_{ids} \qquad \text{(labor\_cost)}
$$

$$
\sum_{i,d:\ a(i,d) = △} \mathrm{work}_{id} \qquad \text{(preference\_violation)}
$$

公平性は、補助変数 $w^{\max}, w^{\min}$(整数、$w^{\max} \ge \sum_d \mathrm{work}_{id} \ge w^{\min}\ (i \in I)$)を足し、$w^{\max} - w^{\min}$ を目的項にします(`fairness_workload`)。特定シフト種別だけの公平性(`fairness_shift_type`)も同じ形で、$\mathrm{work}_{id}$ を対象シフトの $x_{ids}$ に置き換えます。

単発勤務・単発休みの回避(`pattern_penalty`)は、前後の日がある日(初日と最終日を除く)について、0-1 の補助変数 $\ell_{id}$(単発勤務)と $h_{id}$(単発休み)を足し、$\sum_{i,d} (\ell_{id} + h_{id})$ を目的項にします。どちらも上下から挟み、暫定解でも実際の並びと一致させます。

$$
\ell_{id} \ge \mathrm{work}_{id} - \mathrm{work}_{i,d-1} - \mathrm{work}_{i,d+1},\quad \ell_{id} \le \mathrm{work}_{id},\quad \ell_{id} \le 1 - \mathrm{work}_{i,d-1},\quad \ell_{id} \le 1 - \mathrm{work}_{i,d+1}
$$

$$
h_{id} \ge \mathrm{work}_{i,d-1} + \mathrm{work}_{i,d+1} - \mathrm{work}_{id} - 1,\quad h_{id} \le 1 - \mathrm{work}_{id},\quad h_{id} \le \mathrm{work}_{i,d-1},\quad h_{id} \le \mathrm{work}_{i,d+1}
$$

推奨ペア(`preferred_pair`)は、0-1 の補助変数 $g_{ii'd} = |\mathrm{work}_{id} - \mathrm{work}_{i'd}|$ を 4 本の不等式($g \ge a - b$、$g \ge b - a$、$g \le a + b$、$g \le 2 - a - b$)で表し、$\sum_{(i,i') \in \mathrm{推奨},\, d} g_{ii'd}$(別々の日の回数)を目的項にします。過剰人員(`overstaffing_penalty`)は、整数の補助変数 $o_{rd} \ge \sum_{i:\mathrm{role}(i)=r} \mathrm{work}_{id} - \mathrm{req}(r,d)$、$o_{rd} \ge 0$ を足し、$\sum_{r,d} o_{rd}$ を目的項にします。変更量(`schedule_deviation`)は、確定済みでないマスについて $\sum_{i,d} (1 - x_{i,d,s^0(i,d)})$(基準シフト $s^0$ と違う割当になった回数)です。

公平性の $w^{\max}, w^{\min}$ と過剰人員の $o_{rd}$ は片側の不等式だけなので、暫定解では実際の値より緩いことがあります(最適解では一致します)。そのため出力にこれらの補助変数の値を入れ、Validator は目的項をその値で求め、補助変数が実際の値を挟むか($w^{\max} \ge$ 最大、$w^{\min} \le$ 最小、$o_{rd} \ge$ 超過)を確かめます(makespan・色の数と同じ扱い)。

いずれも補助変数は整数(多くは 0 以上の整数の範囲)で、CP-SAT・wingopt.cp のような整数専用のソルバーでも表せます。目的は常に最小化で、複数の目的項は重み付き合計(レベル内)と辞書式(レベル間)の両方に対応させます(次節)。

## 定式化ごとの違い

| 定式化 | モデラー | 変数の数 | 制約の形 | 解けるソルバー |
| --- | --- | --- | --- | --- |
| `daily_assignment/pulp` | PuLP | $\lvert I \rvert \lvert D \rvert \lvert S \rvert$(+ 選んだ候補の補助変数) | 線形(上の式そのまま) | CBC |
| `daily_assignment/pyscipopt` | PySCIPOpt | 同上 | 線形 | SCIP |
| `daily_assignment/cpsat` | CP-SAT | 同上 | 線形(整数の係数) | CP-SAT |
| `daily_assignment/wingopt` | wingopt | 同上 | 線形 | `wingopt.mip`・`wingopt.cp`・`wingopt.ls`(`wingopt.lp` は 0-1 変数を扱えず UNSUPPORTED) |
| `daily_assignment/highspy` | HiGHS | 同上 | 線形 | HiGHS |
| `daily_assignment/ortools` | OR-Tools(pywraplp) | 同上 | 線形 | GLOP・PDLP・CLP はいずれも LP 専用のため UNSUPPORTED |
| `daily_assignment/glpk` | GLPK(このベンチの線形式の層) | 同上 | 線形 | GLPK |

`max_consecutive_work`・`rest_interval` は窓(ウィンドウ)ごとの線形不等式として表していますが、CP-SAT や wingopt.cp に `AddAutomaton` 相当の大域制約があれば、禁止する並びをオートマトン 1 つで表す別定式化(`sequence/cpsat`・`sequence/wingopt`)も比較候補になります(このベンチにはまだありません)。窓ごとの不等式より制約の本数が減り、伝播も強くなりやすい一方、wingopt 側に同等の大域制約が無ければ UNSUPPORTED として残ります(wingopt の不具合・不足として記録する候補)。

## 制約・目的の切り替え方針(実行時)

有効にする制約・目的は、既定(`defaults`)を基準に `variants` で上書きします。候補が多いほど「どの組み合わせで wingopt の探索アルゴリズムが有利・不利になるか」を見やすくなります。

```yaml
name: shift_scheduling_solvers
description: 既定の制約・目的での全ソルバー比較と、候補のオン・オフによる比較
problem: shift_scheduling

run:
  timelimit: 30
  threads: 1
  seeds: [0, 1, 2]

defaults:
  constraints: [coverage, unavailable, max_consecutive_work, min_rest_days]
  objective:
    - { labor_cost: 1.0, preference_violation: 50.0 }
    - { fairness_workload: 1.0 }

instances:
  - { loader: random, params: { num_members: 10, num_days: 30, num_roles: 3, num_shift_types: 2, tightness: 0.9 } }

variants:
  - { name: pulp/cbc, formulation: daily_assignment/pulp, solver: cbc }
  - { name: scip, formulation: daily_assignment/pyscipopt, solver: scip }
  - { name: cpsat, formulation: daily_assignment/cpsat, solver: cpsat }
  - { name: wingopt, formulation: daily_assignment/wingopt, solver: wingopt.mip }
  # 公平性(レベル 2)を外し、代わりに過剰人員のペナルティをレベル 1 に足す
  - { name: cpsat-no-fairness, formulation: daily_assignment/cpsat, solver: cpsat,
      objective: [{ labor_cost: 1.0, preference_violation: 50.0, overstaffing_penalty: 5.0 }] }
  # NG ペア・勤務間インターバルも足した厳しい版
  - { name: cpsat-strict, formulation: daily_assignment/cpsat, solver: cpsat,
      constraints: [coverage, unavailable, max_consecutive_work, min_rest_days, forbidden_pair, rest_interval] }
```

## インスタンス生成とベンチマーク軸

難易度は人数・日数そのものより、次の 2 軸の方が解きやすさに直結します。

- **タイトネス**:必要人数 ÷ 基準のシフト表(全てのハード制約を満たして出勤させた表)の出勤者数。1 に近いほど実行可能解を見つけにくくなる
- **制約密度**:NG ペアの本数、連勤上限の厳しさ($M$ が小さいほど効く)、休息間隔の禁止遷移の本数

実験の構成(既存の `bin_packing_*.yaml` の命名に合わせる):

| ファイル | 目的 |
| --- | --- |
| `configs/shift_scheduling_smoke.yaml` | 最小構成(4・6 名・1 週間)で全ソルバーが時間内に解けることの確認 |
| `configs/shift_scheduling_mip.yaml` | 既定の制約・目的で、人数をスケールした比較(12・30・50 名 × 28 日。既定の構成は MIP のソルバーには易しく、根ノードで解けることが多い) |
| `configs/shift_scheduling_solvers.yaml` | 既定の構成での全ソルバー比較と、候補のオン・オフ(公平性を外す・制約を足す)を 0-1 変数を扱える全ソルバーで比べる(上の YAML 例はその一部) |
| `configs/shift_scheduling_tightness.yaml` | タイトネスを 0.6〜1.0 で振った比較(実行可能解を見つける速さ) |
| `configs/shift_scheduling_constraints.yaml` | 8 名 × 14 日で、候補の制約(c1〜c7)、続けて目的項(o1〜o5)を 1 つずつ足していく比較(どの候補が探索を遅くするか。方式の名前は `<ソルバー>-<段>`) |

5 つの実験の結果から、どのソルバーが強いかを [シフト計画問題:どのソルバーが強いか](../findings/shift_scheduling.md) にまとめています。

`sequence/cpsat` のようにソルバーごとに大域制約の持ち方が異なる定式化を足す場合は、他の問題と同じく定式化ごとに Validator を通す小さなインスタンスのテストを付けます。
