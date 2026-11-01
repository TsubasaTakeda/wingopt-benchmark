# wingopt-bench

wingopt と、ライセンスの要らない他のソルバー(CBC・SCIP・CP-SAT)を、同じ問題・同じ条件で比べるベンチマークです。設計は [docs/design.md](docs/design.md) を参照してください。

```mermaid
flowchart LR
    yaml["configs/*.yaml"] --> exp["benchmark<br/>展開と実行"] --> res["results/<br/>1 回 = 1 JSON"]
    res --> agg["集計<br/>results.parquet"]
    agg --> report["reporting<br/>レポート・スライド"]
    agg --> dash["dashboard"]
```

この図の読み方:YAML を 1 回の求解の集合に展開し、子プロセスで解いて 1 回ずつ保存します。集計結果から、レポートとダッシュボードを作ります。

## 使い方

```sh
mise install        # Rust・just・uv・node を固定の版で入れる
just sync           # Python の依存(全ソルバー)を揃える
just check          # lint・型・テスト
just bench          # configs/ から実験を選んで実行する
```

## 構成

| ファイル | 役割 |
| --- | --- |
| `pyproject.toml` | パッケージ定義(uv)。ソルバーは extras(cbc・scip・cpsat・wingopt) |
| `uv.lock` | 依存の固定 |
| `.python-version` | Python の版(3.14。ortools の wheel の都合) |
| `.config/mise.toml` | ツールの版の固定 |
| `justfile` | コマンドの入口 |
| `CLAUDE.md` | 規則と、AI が間違えやすい点 |
| `configs/` | 実験の YAML |
| `docs/` | 設計・問題の解説・生成したレポート |
| `src/wingbe/` | 本体 |
| `tests/` | テスト |
