# wingopt-bench

wingopt(../wingopt)と、ライセンスの要らない他のソルバー(CBC・CLP・HiGHS・GLOP・PDLP・CP-SAT・SCIP・GLPK)を、
同じ問題・同じ条件で比べるベンチマーク。設計と実装計画は docs/design.md、ソルバーの一覧は docs/index.md。

## 完了の定義

- just check が通ること(ruff format・ruff check・ty・pytest)。
- 環境構築は mise install → just wingopt-wheel → just sync。Rust は wingopt を maturin でビルドするために要る。
- Windows では just のレシピは pwsh で動く。長いコマンドは標準入力を閉じて(< /dev/null)実行する。

## ベンチの回し方(3 段)

測る目的ごとに分け、普段のやり取りは段 1 だけで回す。

| 段 | いつ | レシピ | 中身・目安 |
| --- | --- | --- | --- |
| 1 課題の確かめ | wingopt から返答が来たとき | `just bench-issue <ID>` | `configs/issues/<ID>.yaml`(その課題のインスタンス・wingopt と関係する方式・比べる相手 1〜2 本)を全て解き直す。数分 |
| 2 回帰の確かめ | 返答を何件か片付けたとき | `just bench-quick` | configs/ の全ての実験を、最も小さいインスタンス・seed 1 つ・10 秒までに縮めて回す(結果は `results/<実験>_quick`)。15〜30 分 |
| 3 本番の測定 | 夜間・週末など作業しない時間 | `just bench-all` | configs/ の全ての実験。数時間。レポート・スライドはこの結果から作る |

- 課題を書くときは `configs/issues/<ID>.yaml` も足し、issues.md の再現の方法に `just bench-issue <ID>` と書く。
  課題が解消したら YAML も消す。数分で終わる大きさ・方式に絞る(大きいインスタンスは段 3 で測る)。
- 段 1・2 は工夫の効果をノード数・反復回数で判断する(時間帯に左右されない)。秒数を比べて結論にするのは
  段 3(または、比べる相手を同じ回に並べた段 1)だけ。
- 派生(ablation)の方式は、既定の wingopt が時間内に解けるサイズで比べる。既定が時間切れになる
  インスタンスでは派生も全て時間切れになり、差が出ない。
- wingopt だけを作り直したときは `--rerun 'wingopt*'` で wingopt の方式だけを解き直せる
  (秒数を比べる段 3 では、規則どおり全ソルバーを解き直す)。

## 規則

- 問題を足すときは、dtos・ローダー・Validator・View・定式化・解説 Markdown・spec.py を同時に足す。
- **全ソルバーで比べる。** どの問題も全モデラーの定式化を持ち、実験の YAML には全ソルバーを並べる
  (向き不向きに関わらず。tests/test_formulations.py が確かめる)。扱えない組み合わせ(LP 専用の
  ソルバーに整数変数)は黙って緩和を解かず UnsupportedModelError を送出し、UNSUPPORTED として残す。
- ソルバーを足すときは、SolverName・ModelerName・MODELER_SOLVERS(config.py)、モデラーの基底
  (modelers/)、全問題の定式化、reporting/style.py の系統、docs/index.md の表を同時に足す。
- レポートは just report で作る。規則は docs/reports/README.md(数値と図は結果から作り、地の文は
  テンプレートの定型文だけ。図が作れなければエラー。正しさの食い違いは結論の下に全て出す)。
- 図の色・記号は reporting/style.py だけで決める(系統ごとに固定。1 枚の図の系列は 6 本まで)。
- 新しい定式化は、Validator を通る小さなインスタンスのテストを必ず付ける。
- 目的は常に最小化。最大化したい項は負の重みで表す(基底クラスが向きを揃える)。
- レポートとスライド(docs/reports/)は生成物。手で編集しない。
- wingopt は just wingopt-wheel で作ったリリースビルドの wheel(wheels/)だけを使う。editable install に
  戻さない(editable は ../wingopt の just py-dev が作るデバッグビルドを読み、10〜20 倍遅く測ってしまう。
  ベンチの子プロセスが _core を開いたままにして wingopt 側のビルドも失敗させる)。
- 結果を比べるときは、記録された wingopt の commit・dirty・profile(wheels/wingopt-build.json)が
  同じものどうしで比べる。wingopt を作り直す(just wingopt-wheel)のは、ベンチが動いていないときだけ。
- **ベンチが動いている間は、重い処理(レポート・スライド・サイトの生成、ビルド、別のベンチ)を動かさない。**
  時間が揺れる(2026-11-01 の測定は、どのソルバーも反復回数は同じまま最大 2.7 倍遅く出た)。
  別の時間帯に測った結果どうしの秒数を比べるときは、比べる相手のソルバーも同じ時間帯に測り直す。
  段 1・2 は数分〜30 分で終わるので、終わるまで待つ。段 3 は作業しない時間に回し、その間は作業を止める。
- 外部のソルバーのコードを wingopt へ持ち込まない(wingopt の方針。ベンチは比べるだけ)。
- wingopt の不具合や不足(例:wingopt.mip に lp.* のパラメータを渡せない)は、wingopt 側の課題として記録し、ベンチ側で回避しない。
- **wingopt とのやり取りは ../wingopt/docs/issues.md だけで行う。** 決まりはそのファイルの「決まり」の表:
  - ベンチは「課題」を書く(次の番号の ID。ID は使い回さない。数値・測った wingopt の commit・再現の方法を書く)。
  - wingopt が直すと、課題を消して「返答」に 1 行書く。ベンチはその commit の wheel で測り直し、解消していれば
    返答の行を消す。足りなければ同じ ID で課題に戻して数値を書き直す。
  - このファイルはどちらのリポジトリにもコミットしない(履歴は残さない)。wingopt 側のコミットもしない。
  - 返答に従って測り直すときは、just wingopt-wheel で返答の commit の wheel を作ってから(ベンチが動いていないとき)。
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
  0-1 変数を使う定式化も wingopt.lp で解かせる(UnsupportedError を UNSUPPORTED として残す)。
- 時間は 2 つある。solve_time_sec(壁時計)はモデルの受け渡しを含み、PuLP では MPS ファイルの書き出しと
  CBC の起動が入る。solver_time_sec はソルバー自身の時間で、LP の速さの比較はこちらを使う。
  Windows 版の SCIP の getSolvingTime は秒単位でしか進まないため、optimize() を壁時計で計っている。
- CP-SAT は連続変数を扱えないため、輸送量などは整数変数にする。乱数のデータを全て整数にして、
  同じ問題を CP-SAT でも解けるようにする(輸送問題は完全単模なので LP の最適値と一致する)。
  小数のデータを持つ問題(生産計画・配合)は CP-SAT で同じ問題を表せないので、spec.py で
  `Formulation.not_representable` を使い UNSUPPORTED として残す(整数に丸めて別の問題を解かない)。
- GLPK にはモデラーが無い。modelers/linear_builder.py の LinearModel に書く。等式は `==` ではなく
  `expr.equal_to(rhs)`(`==` を上書きすると型が壊れるため)。
- PDLP は一次法。既定の終了判定は右辺全体の L2 ノルムに対する誤差 1e-6 なので、制約 1 本ずつでは
  1e-4 程度ずれ、Validator(1e-6)の違反になる。それも結果として残し、許容誤差を 1e-8 に絞った
  pdlp-tight を並べる。OR-Tools の solver_params の入れ子の項目は点で区切って書く
  (例 termination_criteria.simple_optimality_criteria.eps_optimal_relative)。
- wingopt.cp・wingopt.ls は整数・0-1 変数だけを扱う(連続変数を持つモデルは UNSUPPORTED)。wingopt.mip・
  wingopt.lp は大域制約(all_different・element・no_overlap・cumulative など)を断る。大域制約を使う
  定式化は別の定式化 ID(例 interval/cpsat・interval/wingopt)にし、全モデラーの MIP の定式化も必ず持つ。
  wingopt.ls は最適性を示さず ls.iterations(既定 10 万回)で止まるので、実験では大きくして時間制限で止める。
- makespan・色の数のように「全てがこの値以内」を表す目的は、出力にその値を持ち、Validator は制約
  (completion・color_limit)で確かめ、目的項は出力の値を読む。暫定解で変数が緩くても、目的値の食い違いに
  しない(出力から求め直すと、申告した目的値より小さくなる)。
- Run.key() は設定と入力(ローダーが作ったデータ)のハッシュで、wingopt の commit を含まない。
  コードや wingopt の wheel を直しただけでは解き直されないので、--rerun(全て)か
  --rerun 'wingopt*'(方式の名前のパターン)を使う。just bench-issue は常に全て解き直す。
- 1 回の求解は子プロセス(benchmark/worker.py)で動く。worker の中で例外を握りつぶさず、
  SolveLog の ERROR と理由として記録する。
