# wingopt-bench の全操作の入口。`just` だけでレシピ一覧を表示する。
# ツールのバージョンは .config/mise.toml、Python の依存は pyproject.toml と uv.lock で固定する。

# Windows では pwsh を使い、日本語の出力が文字化けしないよう UTF-8 にする
set windows-shell := ["pwsh.exe", "-NoLogo", "-NoProfile", "-Command", "[Console]::OutputEncoding = [Text.Encoding]::UTF8;"]

# レシピ一覧を表示する
default:
    @just --list --unsorted

# wingopt の wheel(just wingopt-wheel が作る)
wingopt_wheel := "wheels/wingopt-0.0.0-cp310-abi3-win_amd64.whl"

# 依存を揃える(全ソルバーの extras を含む。wingopt は wheels/ のリリースビルドの wheel)
sync:
    @{{ if path_exists(wingopt_wheel) == "true" { "echo wingopt: " + wingopt_wheel } else { error("wheels/ に wingopt の wheel がありません。先に just wingopt-wheel を実行してください") } }}
    uv sync --locked --all-extras

# wingopt(../wingopt)をリリースビルドの wheel にして wheels/ に置き、入れ直す。ベンチの実行中は止まる
# (例:just wingopt-wheel --commit 044c435。commit を指定すると、wingopt の作業途中の変更を含めずに作る)
wingopt-wheel *args:
    uv run --no-sync python tools/wingopt_wheel.py {{ args }}

# コードを整形する
fmt: sync
    uv run --locked ruff format .
    uv run --locked ruff check --fix .

# lint・型・テスト
check: sync
    uv run --locked ruff format --check .
    uv run --locked ruff check .
    uv run --locked ty check
    uv run --locked pytest -q

# configs/ から実験を選んで実行する(--config configs/x.yaml で指定、--rerun で結果があっても解き直す。
# --rerun 'wingopt*' のように方式の名前のパターンを挙げると、それだけを解き直す)
bench *args: sync
    uv run --locked python -m wingbe.benchmark {{ args }}

# 段 1 課題の確かめ:configs/issues/<ID>.yaml を全て解き直す(例:just bench-issue MIP-3。数分)
bench-issue id: sync
    uv run --locked python -m wingbe.benchmark --config configs/issues/{{ id }}.yaml --rerun

# 段 2 回帰の確かめ:configs/ の全ての実験を、最も小さいインスタンス・seed 1 つ・10 秒までに縮めて回す
bench-quick *args: sync
    uv run --locked python -m wingbe.benchmark --all --quick {{ args }}

# 段 3 本番の測定:configs/ の全ての実験(数時間。作業しない時間に回し、その間は重い処理を動かさない)
bench-all *args: sync
    uv run --locked python -m wingbe.benchmark --all {{ args }}

# ===== レポート・サイト・スライド(規則は docs/reports/README.md) =====

# 結果からレポートの Markdown と図を作る(例:just report transportation_lp)
report experiment: sync
    uv run --locked python -m wingbe.reporting {{ experiment }}

# サイトとスライドのための npm の依存を揃え、KaTeX と Mermaid を docs/assets/vendor/ に写す
vendor:
    npm ci --no-audit --no-fund
    node tools/vendor.mjs

# サイトを site/ に作る(リンク切れなどの警告もエラーにする)
docs: sync vendor
    uv run --locked mkdocs build --strict

# サイトを手元で見る(http://127.0.0.1:8000。外部には公開しない)
docs-serve: sync vendor
    uv run --locked mkdocs serve --dev-addr 127.0.0.1:8000

# レポートをスライド(slides/<実験>.html と .pdf)にする。図は HTML の隣に写す。PDF は Chrome か Edge を使う
slides experiment: vendor
    node -e "require('fs').cpSync('docs/reports/{{ experiment }}', 'slides/{{ experiment }}', { recursive: true })"
    npx marp docs/reports/{{ experiment }}.md --html --allow-local-files -o slides/{{ experiment }}.html
    npx marp docs/reports/{{ experiment }}.md --pdf --allow-local-files -o slides/{{ experiment }}.pdf
