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
- 1 回の求解は子プロセス(benchmark/worker.py)で動く。worker の中で例外を握りつぶさず、
  SolveLog の ERROR と理由として記録する。
