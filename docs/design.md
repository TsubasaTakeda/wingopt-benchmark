# wingopt-bench 設計評価と実装計画

対象:`wingopt-bench` リポジトリを立ち上げる開発者(AI エージェントを含む)。`wingopt` の隣(`../wingopt`)に置く。

## 1. 結論

提示された設計の骨格(入力・定式化・検証・表示の分離、問題ごとの `ProblemSpec`、YAML による実験制御)はそのまま採用する。ただし次の 8 点を直してから実装に入る。

**初期の対象ソルバー**は、ライセンスの要らない CBC(PuLP)・SCIP(PySCIPOpt)・CP-SAT(OR-Tools)・wingopt の 4 つ。Gurobi・Hexaly は初期の対象外とし、後から足せる形(8 章)だけを残す。

| # | 問題 | 修正 |
| --- | --- | --- |
| 1 | **wingopt 自身が比較対象にいない** | `modelers/wingopt_optimizer.py` を足し、`wingopt.lp` / `wingopt.mip` を比べる(本来の目的) |
| 2 | 定式化がモデラー名で決まり、同じモデラーで 2 つの定式化(例:時間添字型と離接型)を比べられない | 定式化 ID を `<定式化名>/<モデラー>`(例 `disjunctive/pulp`)にし、実験の 1 単位を `Variant = 定式化 × ソルバー × ソルバー設定 × 制約 × 目的` で明示する |
| 3 | 1 回の求解を同じプロセスで動かすと、ハング・メモリ・ライセンスの失敗が実験全体を止める | 1 回の求解を子プロセスで実行し、壁時計で強制終了する。結果は 1 回 = 1 ファイルで保存し、途中から再開できるようにする |
| 4 | Excel を正本にすると、差分・集計・再読込が重い(`read_excel` の往復が複雑) | 正本は JSON(1 回分)+ Parquet(集計)。Excel は出力形式の 1 つにする |
| 5 | ソルバーのログ解析に頼ると、時刻・値が不正確になりやすい | コールバックで取れるもの(SCIP・Gurobi・CP-SAT・Hexaly・wingopt)はコールバックで `LogRow` を作る。ログ解析は CBC など取れないものだけ |
| 6 | 解の正しさをソルバーの申告に頼っている | Validator が制約に加えて**目的値も出力から再計算**し、ソルバーの申告値と突き合わせる |
| 7 | レポート・スライド・ダッシュボードの作り方が決まっていない | Markdown を唯一の原稿にし、MkDocs(閲覧)と Marp(スライド)を同じ原稿から作る。ダッシュボードは Streamlit + Plotly |
| 8 | 綴りの誤り(`optimzier`・`priorigy`・`pyscipopt_optimzier.py`) | 実装前に直す(`optimizer`・`priority`) |

## 2. 全体像

```mermaid
flowchart LR
    yaml["configs/*.yaml<br/>実験の定義"] --> exp["benchmark/experiment.py<br/>Variant × Instance × Seed に展開"]
    exp --> runner["benchmark/runner.py<br/>子プロセスで 1 回ずつ実行"]
    runner --> uc["optimization/usecases/solve_usecase.py<br/>load → build → solve → validate"]
    uc --> res["results/&lt;実験&gt;/runs/*.json"]
    res --> agg["benchmark/results.py<br/>集計 → results.parquet"]
    agg --> report["reporting/<br/>Markdown レポート + 図"]
    report --> site["MkDocs サイト"]
    report --> slides["Marp スライド"]
    agg --> dash["dashboard/<br/>Streamlit"]
```

この図の読み方:YAML を 1 回の求解の集合に展開し、子プロセスで解いて 1 回ずつ保存する。集計結果から、レポート(サイトとスライド)とダッシュボードの両方を作る。

## 3. 設計の詳細

### 3.1 ディレクトリ構成(修正版)

```text
wingopt-bench/
├── pyproject.toml            # uv。ソルバーは extras(cbc, scip, cpsat, wingopt)
├── justfile                  # コマンドの入口(7 章)
├── configs/                  # 実験 YAML
├── docs/                     # MkDocs の原稿(問題の解説はここ)
│   ├── problems/<問題>.md    # 問題の解説(必須。テンプレートは 3.7)
│   └── reports/              # 生成したレポート(コミットするかは 8 章)
├── results/                  # 実行結果(git 管理外)
├── src/wingbe/
│   ├── optimization/
│   │   ├── common/
│   │   │   ├── config.py             # OptimizationConfig・SolverName・ModelerName
│   │   │   ├── data_loader_base.py
│   │   │   ├── optimizer_base.py     # OptimizerBase・StagedOptimizerBase
│   │   │   ├── output_view_base.py   # metrics・segments(ガントチャート用)
│   │   │   ├── problem_spec.py       # Formulation・ProblemSpec・登録
│   │   │   ├── solve_log.py          # OptimizationStatus・LogRow・StageLog・SolveLog
│   │   │   ├── validator_base.py
│   │   │   ├── log_parsers/          # コールバックが無いソルバーだけ(当面 cbc)
│   │   │   └── modelers/             # モデラーごとの基底クラス(商用は将来ここに足す)
│   │   │       ├── pulp_optimizer.py
│   │   │       ├── pyscipopt_optimizer.py
│   │   │       ├── cpsat_optimizer.py
│   │   │       └── wingopt_optimizer.py   # 追加
│   │   ├── usecases/solve_usecase.py
│   │   └── problems/<問題>/
│   │       ├── dtos.py               # Input・Output(小さければ 1 ファイル)
│   │       ├── data_loaders/         # random.py・file.py など
│   │       ├── formulations/         # 定式化 × モデラー(旧 optimizers/)
│   │       ├── validator.py
│   │       ├── view.py
│   │       └── spec.py               # ProblemSpec の登録
│   ├── benchmark/
│   │   ├── experiment.py   # YAML の読み込み・検証・展開
│   │   ├── runner.py       # 子プロセス実行・時間の監視・再開
│   │   ├── worker.py       # 子プロセスの入口(1 回分を解いて JSON を書く)
│   │   └── results.py      # 集計(Parquet)と指標
│   ├── reporting/
│   │   ├── figures.py      # 図(matplotlib / plotly → SVG/PNG)
│   │   ├── report.py       # レポートの Markdown を組み立てる
│   │   └── templates/      # Jinja2 のテンプレート
│   └── dashboard/          # Streamlit(app.py・markdown_view.py・style.py)
└── tests/
```

主な変更点:

| 変更 | 理由 |
| --- | --- |
| `optimizers/` → `formulations/`、ファイル名は `<定式化名>_<モデラー>.py` | 同じモデラーで複数の定式化を比べるため |
| `dtos/`・`validators/`・`views/` は最初は 1 ファイル(`dtos.py` など) | 階層を浅く保つ。大きくなってから分ける |
| `worker.py` を追加 | 子プロセスの入口を 1 か所にするため |
| `reporting/` を `benchmark/` から分ける | 実行と報告の責務を分けるため(レポートは結果だけから作れる) |

### 3.2 実験の 1 単位(Variant と Run)

```mermaid
classDiagram
    class Experiment {
        name
        problem
        run: RunSettings
        instances: list~InstanceSpec~
        variants: list~Variant~
    }
    class Variant {
        name
        formulation   %% 例 disjunctive/pulp
        solver        %% 例 cbc
        solver_params %% ソルバー固有(任意)
        constraints   %% 既定を上書き(任意)
        objective     %% 既定を上書き(任意)
    }
    class Run {
        variant
        instance
        seed
        key()  %% 内容のハッシュ(再開と重複排除)
    }
    Experiment "1" --> "*" Variant
    Experiment "1" --> "*" Run : 展開
```

この図の読み方:YAML の `variants` と `instances` と seed の直積が `Run` になる。`Run.key()` は内容のハッシュで、同じ内容の実行は再実行しない。

### 3.3 YAML(修正版)

```yaml
name: flexible_job_shop_solvers
description: MIP(PuLP/CBC・PySCIPOpt/SCIP・wingopt)と CP-SAT の、インスタンスの大きさごとの比較
problem: flexible_job_shop

run:
  timelimit: 30
  timelimit_scope: total        # total | per_priority
  threads: 1
  seeds: [0, 1]                 # 個数ではなく値を書く(再現できる)
  repeat: 1                     # 同じ seed の繰り返し(時間のばらつきを見るとき)

defaults:
  constraints: [operation_is_assigned, precedence, no_overlap]
  objective:                    # 優先度順。各要素が 1 レベルの重み
    - { makespan: 1 }

instances:
  - { loader: random, params: { num_jobs: 4, num_machines: 3, min_operations: 2, max_operations: 4 } }

variants:
  - { name: pulp/cbc, formulation: disjunctive/pulp, solver: cbc }
  - { name: scip, formulation: disjunctive/pyscipopt, solver: scip }
  - { name: wingopt, formulation: disjunctive/wingopt, solver: wingopt.mip,
      solver_params: { mip.node_selection: best_first } }
  - { name: cpsat, formulation: interval/cpsat, solver: cpsat }
  # 制約を変えた比較:同じ定式化で constraints だけ上書きする
  - { name: cpsat-no-prec, formulation: interval/cpsat, solver: cpsat,
      constraints: [operation_is_assigned, no_overlap] }
```

- 制約・目的・定式化の比較は、`variants` の上書きで表す(軸を増やす構文は作らない。必要になってから `matrix:` を検討)。
- 読み込みは pydantic v2 で検証し、未知のキー・存在しない定式化・非対応のソルバーの組を**実行前に**エラーにする。
- `python -m wingbe.benchmark` を引数なしで実行すると `configs/` の候補を番号で選ばせる。CI や再実行のため、`--config configs/x.yaml` でも指定できるようにする。

### 3.4 基底クラスの修正点

| 対象 | 修正 |
| --- | --- |
| `OptimizerBase._weighted_sum` | 抽象メソッドにせず、既定の実装(`sum(w * t)`)を持たせる。遅いモデラー(gurobipy の `quicksum` など)だけ上書きする |
| `OptimizerBase.solve` | 構築の時間と求解の時間を分けて `SolveLog` に記録する(`build_time_sec`、`solve_time_sec`)。公平な比較のため、時間制限は求解の時間だけに掛ける |
| `StagedOptimizerBase` | `_add_objective_upper_bound(objective, upper_bound)` に許容誤差を渡す(`best + max(abs_tol, rel_tol·|best|)`)。最大化の向きは基底クラスで最小化に揃える |
| `timelimit_scope` | `total`:全レベルで共有(残り時間を次のレベルへ)、`per_priority`:レベルごとに同じ時間。どちらも打ち切ったレベルは `_skipped_levels` で `NOT_FOUND` として残す |
| `LogInfo` → `SolveLog` | 名前をそろえる。保存は `to_json` / `from_json`。Excel は `reporting` 側の出力にする |
| `OptimizationStatus` | `UNKNOWN` は使わない(どの状態にも当てはまらないときは `ERROR` + 理由)。代わりに `UNAVAILABLE`(ソルバーが入っていない)を足し、その方式を飛ばして他の方式は続ける |
| `LogRow` | `node` と `iteration` は取れないソルバーがあるので `None` を許す(現状どおり)。`source: "callback" | "log_file"` を足して、値の出どころを残す |
| `ValidationResult` | `objective_terms`(出力から再計算した値)を足し、`SolveLog` の値と相対 1e-6 で突き合わせる |
| `Formulation` | `id`(`disjunctive/pulp`)・`optimizer`・`description`・`doc`(解説 Markdown の節へのリンク)を持つ |

### 3.5 wingopt のつなぎ方

| 項目 | 内容 |
| --- | --- |
| 導入 | `uv add --editable ../wingopt/bindings/python`(maturin でビルドされる)。`extras: wingopt` |
| モデラー | `wingopt.Model`(`add_vars`・`add_constraint`・連鎖比較・`@`)。`NativeBackend("wingopt.mip").solve(model.build(), Config(...))` |
| ソルバー名 | `wingopt.lp`・`wingopt.mip`。パラメータは `solver_params` をそのまま `Config.params` に渡す |
| 辞書式 | wingopt のエンジンは複数レベルの目的を直接扱わないので `StagedOptimizerBase` を継承する。`Model.build()` の後は変更できないため、レベルごとにモデルを作り直す(固定した目的は制約として足す) |
| 探索ログ | `Log.events`(`incumbent` の時刻・作業量・値)から `LogRow` を作る。ログ解析は要らない。`node` は今は取れない(`work` は LP の反復回数なので `iteration` に入れる) |
| 制約 | wingopt は単一スレッド。`threads` は 1 のみ受け付け、他はエラー |

### 3.6 実行(子プロセスと再開)

```mermaid
sequenceDiagram
    participant R as runner.py
    participant W as worker.py(子プロセス)
    participant FS as results/
    R->>FS: 既に Run.key() の JSON があるか
    alt ある
        R-->>R: 飛ばす(再開)
    else ない
        R->>W: Run を JSON で渡して起動
        W->>W: load → build → solve → validate
        W->>FS: runs/<key>.json と solver.log を書く
        R->>R: timelimit + 余裕(例 +30 秒)で強制終了を監視
        Note over R,W: 強制終了・異常終了は ERROR として記録する
    end
```

- 子プロセスは `multiprocessing` の spawn ではなく、`python -m wingbe.benchmark.worker` を `subprocess` で起動する(ソルバーのネイティブライブラリの状態を持ち越さない)。
- 1 回分の JSON に、環境(CPU・OS・Python・各ソルバーの版・git の commit)を必ず入れる。

### 3.7 ドキュメント・レポート・スライド

**原稿は Markdown の 1 つだけ**にし、閲覧用のサイトとスライドを同じ原稿から作る。

```mermaid
flowchart LR
    prob["docs/problems/*.md<br/>(手で書く)"] --> mk["MkDocs Material<br/>just docs"]
    res["results.parquet"] --> gen["reporting/report.py"]
    prob --> gen
    gen --> rep["docs/reports/&lt;実験&gt;.md<br/>+ 図(SVG)"]
    rep --> mk
    rep --> marp["Marp CLI<br/>just slides &lt;実験&gt;"]
```

- サイト:MkDocs Material(Mermaid・数式(KaTeX)・タブに対応)。
- スライド:同じ Markdown を Marp で HTML / PDF にする。スライドの区切りは `---`、サイトでは区切りを表示しない設定にする。1 枚 = 1 つの主張(見出し 1 つ + 図 1 つが基本)。
- 図:結果の図は matplotlib か Plotly で SVG にする(色はソルバーごとに固定)。問題の構造図は Mermaid。

**問題の解説(`docs/problems/<問題>.md`)のテンプレート**(この順序と節を必須にし、テストで検査する):

| 節 | 内容 | 必須の図 |
| --- | --- | --- |
| 実務での例 | どんな現場の問題か(例:工場の機械への作業の割り当てと順序) | 現場のイメージ図(Mermaid) |
| 問題の定義 | 入力・出力・制約・目的を言葉で | 小さな例の解(ガントチャートなど) |
| 定式化 | 記号表 → 数式 | — |
| 定式化ごとの違い | モデラー・定式化ごとの違い(変数の数・制約の形) | 比較表 |

**レポート(`docs/reports/<実験>.md`、生成する)の構成**:

| 順 | 節 | 内容 | 図 |
| --- | --- | --- | --- |
| 1 | 結論 | 3 行以内:どれが、どの大きさで、どれだけ良いか | 要約の表 1 つ |
| 2 | 問題 | 実務の例と定義(問題の解説から要約を引用) | 問題の構造図・小さな例の解 |
| 3 | 比べた定式化とソルバー | Variant の一覧と違い | 比較表 |
| 4 | 結果のまとめ | 解けた数・時間・ギャップ | 性能プロファイル(Dolan–Moré)、大きさ × 方式のヒートマップ |
| 5 | 詳細 | インスタンスごとの値 | 時間 × 目的値・限界の収束曲線、最良解のガントチャート |
| 6 | 実験条件 | 環境・版・時間制限・seed | — |

- 冗長さを除くため、レポートは**生成した数値と図だけ**で構成し、地の文はテンプレートの定型文(1〜2 行)に限る。
- 「図を必ず使う」を守らせるため、`report.py` は各節の図が生成できないとエラーにする。`tests/` で、問題の解説に必須の節と図(Mermaid のブロック)があるかを検査する。

### 3.8 ダッシュボード

**要件**:(1)とにかく見やすいこと、(2)Markdown で書いた問題の解説(Mermaid の図・数式・表を含む)を、結果と同じ画面の流れで読めること。

**Streamlit + Plotly を使い、Markdown の描画部品(`dashboard/markdown_view.py`)を自作する。** 候補の比較:

| ツール | 見やすさ | 問題の解説(Markdown)の表示 | 作りやすさ | 判断 |
| --- | --- | --- | --- | --- |
| Streamlit | テーマ + Plotly で整う。タブ・列・指標カードが揃う | 表・数式(`$…$`・`$$…$$`、KaTeX)は `st.markdown` で表示できる。Mermaid は mermaid.js を埋め込む小さな部品で表示する | Python だけ。集計コードをそのまま使える | **採用** |
| Dash | 配置を細かく作り込める | 数式は `dcc.Markdown(mathjax=True)`。Mermaid は同じく自作 | コールバックが多く、コードが 2〜3 倍 | 不採用 |
| Observable Framework・Evidence(Markdown ベースの静的サイト) | 最も美しい | Mermaid は表示できるが、数式の書き方が MkDocs・Marp と違い、原稿を共有できない | Node・JS / SQL が増え、集計が二重になる | 不採用 |
| MkDocs サイトに Plotly の HTML を埋め込む | 読み物としてはきれい | そのまま表示できる | 絞り込みが Plotly の範囲に限られ、インスタンスを選んで深掘りしにくい | 不採用(レポートの側で使う) |

**問題の解説を表示する仕組み**:`docs/problems/<問題>.md` を唯一の原稿にし、MkDocs・Marp・ダッシュボードの 3 つが同じファイルを読む。

```mermaid
flowchart LR
    md["docs/problems/*.md<br/>(唯一の原稿)"] --> view["dashboard/markdown_view.py"]
    view -- "文章・表・数式" --> st["st.markdown(KaTeX)"]
    view -- "mermaid ブロック" --> mm["mermaid.js を埋め込む部品<br/>(mermaid.min.js は同梱)"]
    view -- "画像" --> img["st.image"]
```

- 原稿の書き方を 3 つのツールが共通に読める範囲に揃える:数式は `$…$` と `$$…$$`、図は ```` ```mermaid ````、表は GitHub 形式、MkDocs 独自の記法(admonition・タブ)は使わない。`tests/` でこの範囲の記法だけを使っているかを検査する。
- Mermaid の色は、ダッシュボードのテーマ(明・暗)に合わせる。

**画面構成**(実験を左の欄で選び、上のタブで切り替える。各タブは「1 画面 = 1 つの問い」):

| タブ | 答える問い | 内容 |
| --- | --- | --- |
| 問題 | 何を解いているか | 問題の解説(Markdown)をそのまま表示。右の列に、選んだインスタンスの大きさ(変数・制約の数) |
| 概要 | どれが良いか | 指標カード(解けた数・時間の幾何平均・平均ギャップ)、性能プロファイル、インスタンス × 方式のヒートマップ(状態とギャップ) |
| 収束 | どう良くなっていくか | 選んだインスタンスの、時間 × 目的値・限界の曲線(方式を重ねる) |
| 解 | どんな解か | 最良解のガントチャート(`OutputView.segments`)と指標(`metrics`)、Validator の結果 |
| 比較 | 2 つの方式の差は | 2 つの方式を選び、インスタンスごとの散布図(時間・目的値)と差の表 |

**見やすさの規則**(ダッシュボードの CLAUDE.md に書き、画面を足すときに守る):

- ソルバー・方式ごとの色は全画面で固定する(`dashboard/style.py` に 1 か所だけ定義する)。色だけに頼らず、凡例と線の形も分ける。
- 1 つのグラフに載せる系列は 6 本まで。多いときは選択で絞る。
- 数値は桁を揃え、単位を見出しに書く。状態は記号と色(optimal ✓ 緑、feasible △ 黄、not_found・error ✗ 赤)で示す。
- 最初に見える範囲(スクロールなし)に結論(指標カード)を置く。
- 明・暗のテーマの両方で読めることを確かめる。

- `just dashboard` で起動する。外部に公開しない(localhost のみ)。
- 共有用に、レポートとは別に Plotly の静的 HTML を書き出す機能を `reporting` に用意する(サーバ不要で渡せる)。

### 3.9 指標(結果の比べ方)

| 指標 | 定義 |
| --- | --- |
| 解けた数 | 時間内に `OPTIMAL` かつ Validator が実行可能と判定した数 |
| 時間 | シフト付き幾何平均(シフト 10 秒)。解けなかったものは時間制限の値 |
| ギャップ | `|best − bound| / max(1, |best|)` |
| 主ギャップ積分 | 時間 × (最良値と既知の最良値の差) の積分(早く良い解を出すか) |
| 正しさ | Validator の違反数と、目的値の再計算との差。食い違いはレポートの先頭に出す |

## 4. 実装計画

各段は「完了の条件」を満たしてからコミットする。

| 段 | 内容 | 完了の条件 |
| --- | --- | --- |
| P0 | 土台:uv・ruff・ty(型チェック)・pytest・just・mise、`src/wingbe` の空の構成、README | `just check` が通る |
| P1 | `common/`(config・solve_log・各基底クラス・problem_spec)と単体テスト | 基底クラスのテストが通る(偽のモデラーで、辞書式・時間制限の共有・打ち切りを確かめる) |
| P2 | 最初の問題 `bin_packing`(dtos・random ローダー・Validator・View・解説 Markdown)と `pulp_optimizer.py`(CBC) | 小さなインスタンスで解けて、Validator が実行可能と判定する。解説の必須節の検査が通る |
| P3 | `experiment.py`(YAML の検証と展開)・`worker.py`・`runner.py`(子プロセス・強制終了・再開)・`results.py`(Parquet) | `just bench --config configs/bin_packing_smoke.yaml` が通り、途中で止めて再実行すると続きから動く |
| P4 | `pyscipopt`・`cpsat`・`wingopt` のモデラー基底と bin_packing の定式化(コールバックによる `LogRow`) | 4 方式の比較が 1 つの YAML で動き、目的値の再計算が一致する |
| P5 | `reporting/`(図・レポート生成)と MkDocs・Marp | `just report <実験>` でレポートの Markdown と図ができ、`just docs`・`just slides <実験>` が通る |
| P6 | `dashboard/`(Streamlit、Markdown の描画部品、見やすさの規則) | `just dashboard` で 5 つのタブが表示され、問題の解説の Mermaid・数式・表が正しく描画される |
| P7 | `flexible_job_shop`(時間添字型・離接型・区間変数型の定式化) | 3.3 の YAML が動き、レポート・スライド・ダッシュボードに出る |

商用ソルバー(Gurobi・Hexaly)は初期の対象外。足すときは `modelers/` に基底クラスを 1 つ、問題ごとに定式化を 1 つ足し、extras に入れる(本体の変更は要らない設計にしておく)。

## 5. 依存(extras で分ける)

| 用途 | パッケージ |
| --- | --- |
| 本体 | pydantic、pyyaml、polars、jinja2 |
| ソルバー | `pulp[cbc]`(PuLP 4 は CBC を同梱しない。cbcbox を COIN_CMD で使う)、pyscipopt、ortools(CP-SAT)、wingopt(ローカルのパス) |
| 図・報告 | matplotlib、plotly、kaleido(静的画像)、mkdocs-material、Marp CLI(npm) |
| ダッシュボード | streamlit |

版は推測せず、導入時に実際の最新版を確認して固定する(`uv.lock`、`package-lock.json`)。Python は 3.14(ortools に 3.15 の wheel が無いため)。

## 6. 規則(wingopt-bench の CLAUDE.md に書く)

- 問題を足すときは、dtos・ローダー・Validator・View・定式化・解説 Markdown・`spec.py` を同時に足す。
- 新しい定式化は、Validator を通る小さなインスタンスのテストを必ず付ける。
- レポートとスライドは生成物。手で編集しない。
- 外部のソルバーのコードを wingopt へ持ち込まない(wingopt の方針。ベンチは比べるだけ)。
- wingopt の不具合や不足(例:ノード数が取れない)は、wingopt 側の課題として記録し、ベンチ側で回避しない。

## 7. コマンド(just)

| コマンド | 内容 |
| --- | --- |
| `just bench` | `configs/` から選んで実行(`--config` で指定も可) |
| `just report <実験>` | 結果からレポートの Markdown と図を作る |
| `just docs` / `just docs-serve` | MkDocs のサイトを作る / 手元で見る |
| `just slides <実験>` | レポートを Marp でスライド(HTML / PDF)にする |
| `just dashboard` | Streamlit を起動する |
| `just check` | lint・型・テスト |

## 8. 決定事項(利用者の確認済み)

| 項目 | 決定 |
| --- | --- |
| 設計の修正(1 章の 8 点) | すべて採用 |
| 初期の対象ソルバー | CBC・SCIP・CP-SAT・wingopt(ライセンスの要らないものだけ) |
| 商用ソルバー(Gurobi・Hexaly) | 初期の対象外。後から足せる設計だけ残す |
| Excel の出力 | 残す(`reporting` の出力形式として。正本は JSON・Parquet) |
| 生成したレポートのコミット | する(`docs/reports/`。結果の生データ `results/` は管理外) |
| ダッシュボード | Streamlit + Plotly。見やすさを最優先し、問題の解説(Markdown・Mermaid・数式)を同じ画面で読めるようにする(3.8) |
