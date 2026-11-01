# wingopt-bench

wingopt(../wingopt)と他のソルバー(CBC・SCIP・CP-SAT)を、同じ問題・同じ条件で比べるベンチマーク。
設計と実装計画は docs/design.md。

## 完了の定義

- just check が通ること(ruff format・ruff check・ty・pytest)。
- 環境構築は mise install のあと just sync。Rust は wingopt を maturin でビルドするために要る。
- Windows では just のレシピは pwsh で動く。長いコマンドは標準入力を閉じて(< /dev/null)実行する。

## 規則

- 問題を足すときは、dtos・ローダー・Validator・View・定式化・解説 Markdown・spec.py を同時に足す。
- 新しい定式化は、Validator を通る小さなインスタンスのテストを必ず付ける。
- 目的は常に最小化。最大化したい項は負の重みで表す(基底クラスが向きを揃える)。
- レポートとスライド(docs/reports/)は生成物。手で編集しない。
- 外部のソルバーのコードを wingopt へ持ち込まない(wingopt の方針。ベンチは比べるだけ)。
- wingopt の不具合や不足(例:ノード数が取れない)は、wingopt 側の課題として記録し、ベンチ側で回避しない。
- 全ソースファイルの先頭に、役割・主な内容・関連ファイルを 2〜4 行で書く。
- 1 ファイル 1 責務。300 行を目安に分割する。utils / helpers のような曖昧な名前を使わない。
- 指定できない設定(threads・solver_params など)は黙って無視せず、エラーにする。モデラーの基底の
  max_threads と _check_solver_params で宣言し、YAML を読むとき(実行前)と解く直前の両方で確かめる。
  run: で決める項目(時間制限・スレッド数・seed・ログ)は solver_params で指定させない。

## 読みやすさ(人間が後から読んで分かること)

- メソッド名は「何をするか」が名前だけで分かるようにする。役割ごとに決まった名前を使う(下の表)。
- 変数・属性には、記号・添字の範囲・型(連続 / 整数 / 0-1)・意味を必ずコメントで書く。
  例:`# x[i, b] ∈ {0, 1}:品物 i を箱 b に入れるなら 1`
- 制約・目的項のメソッドの docstring には、意味と数式を 1 行で書く。
  例:`"""どの品物も、ちょうど 1 つの箱に入れる:Σ_b x[i,b] = 1。"""`
- 定式化のファイルは「変数 → 制約 → 目的項 → 解の取り出し」の順に、`# ===== 制約 =====` の見出しで区切る。
- 同じ定式化のモデラー違い(例 assignment_pulp.py と assignment_cpsat.py)は、同じメソッド名・
  同じ順序・同じコメントにして、並べて読み比べられるようにする。

### 定式化の書き方(OptimizerBase を継承するクラス)

| 書くもの | メソッド名 | 呼ばれ方 |
| --- | --- | --- |
| 変数 | `_add_variables(self)` | 必ず呼ばれる |
| 常に入れる構造の制約 | `_add_model_structure(self)` | 必ず呼ばれる(変数の意味を保つ制約・対称性の除去) |
| 制約 | `_add_<制約名>_constraint(self)` | `add_constraints()` が config.constraints に挙がったものだけを呼ぶ |
| 目的項 | `_add_<目的項名>_objective(self) -> Expr` | `add_objectives()` が config.objective で使うものだけを呼ぶ |
| 解の取り出し | `_extract_output(self) -> Output` | 解が見つかったレベルごとに呼ばれる |

制約名・目的項名は、メソッド名から自動で集める(`constraint_names()`・`objective_names()`)。
辞書で登録し直さない。モデラーの基底が実装するのは `_create_model`・`_minimize`・`_value_of`・
`_model_size`・`_add_objective_upper_bound`(辞書式の固定)。

### Validator の書き方(ValidatorBase を継承するクラス)

| 書くもの | メソッド名 |
| --- | --- |
| 制約の検証 | `_check_<制約名>_constraint(self, data, output) -> list[str]`(違反の説明。無ければ空) |
| 目的項の再計算 | `_compute_<目的項名>_objective(self, data, output) -> float` |

名前は定式化と同じにする(tests/test_formulations.py が一致を確かめる)。

## AI が間違えやすい点

- PuLP は 4 系。CBC は同梱されず、extras の pulp[cbc](cbcbox)を COIN_CMD で使う。
  変数は `LpProblem.add_variable`、`solve` は LpSolveStats を返す(`LpStatus` は無い)。
- ortools は Python 3.15 の wheel が無いため、Python は 3.14 に固定している(.python-version)。
- 型チェックは ty(mypy ではない)。`# type: ignore` で黙らせず、型の書き方で直す。
- `uv add` / `uv remove` は extras を外して同期し直すため、そのあと just sync(--all-extras)で揃え直す。
  揃えないと ty と pytest がソルバーを見つけられない。
- Windows で Python から書いたファイルは改行が CRLF になる。`write_bytes(text.encode())` か
  `newline="\n"` で書く(リポジトリは LF。.gitattributes)。
- 制約の名前空間:wingopt は制約グループ名、CP-SAT は整数の係数だけ(目的の重みも整数に限る)。
  0-1 変数を使う定式化は Formulation.supported で wingopt.mip に限る(wingopt.lp は非対応)。
- 時間は 2 つある。solve_time_sec(壁時計)はモデルの受け渡しを含み、PuLP では MPS ファイルの書き出しと
  CBC の起動が入る。solver_time_sec はソルバー自身の時間で、LP の速さの比較はこちらを使う。
  Windows 版の SCIP の getSolvingTime は秒単位でしか進まないため、optimize() を壁時計で計っている。
- CP-SAT は連続変数を扱えないので、LP の問題(transportation)には定式化を作らない。
- 1 回の求解は子プロセス(benchmark/worker.py)で動く。worker の中で例外を握りつぶさず、
  SolveLog の ERROR と理由として記録する。
