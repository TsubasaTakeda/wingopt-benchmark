# wingopt-bench の全操作の入口。`just` だけでレシピ一覧を表示する。
# ツールのバージョンは .config/mise.toml、Python の依存は pyproject.toml と uv.lock で固定する。

# Windows では pwsh を使い、日本語の出力が文字化けしないよう UTF-8 にする
set windows-shell := ["pwsh.exe", "-NoLogo", "-NoProfile", "-Command", "[Console]::OutputEncoding = [Text.Encoding]::UTF8;"]

# レシピ一覧を表示する
default:
    @just --list --unsorted

# 依存を揃える(全ソルバーの extras を含む。wingopt は ../wingopt から maturin でビルドされる)
sync:
    uv sync --locked --all-extras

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

# configs/ から実験を選んで実行する(--config configs/x.yaml で指定も可)
bench *args: sync
    uv run --locked python -m wingbe.benchmark {{ args }}
