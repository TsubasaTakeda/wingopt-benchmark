"""ベンチマークの入口(just bench)。引数なしなら configs/ の候補を番号で選ぶ。

実行のあと results/<実験>/results.parquet を書き、方式ごとの要約を表示する。
関連:experiment.py、runner.py、results.py。
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

import polars as pl

from wingbe.benchmark.experiment import load_experiment
from wingbe.benchmark.records import ROOT
from wingbe.benchmark.results import load_records, summary, to_frame
from wingbe.benchmark.runner import Progress, results_dir, run_experiment

CONFIGS = ROOT / "configs"
RESULTS = ROOT / "results"


def choose_config() -> Path:
    candidates = sorted(CONFIGS.glob("*.yaml"))
    if not candidates:
        raise SystemExit(f"{CONFIGS} に実験の YAML がありません")
    for k, path in enumerate(candidates, start=1):
        print(f"  {k}. {path.stem}")
    answer = input("番号を選んでください: ").strip()
    if not answer.isdigit() or not 1 <= int(answer) <= len(candidates):
        raise SystemExit(f"1〜{len(candidates)} の番号を入力してください")
    return candidates[int(answer) - 1]


def report_progress(p: Progress) -> None:
    run = p.run
    head = f"[{p.index}/{p.total}] {run.variant} | {run.instance_label} | seed={run.request.seed}"
    if p.skipped or p.record is None:
        print(f"{head} | 結果あり(飛ばす)")
        return
    log = p.record.result.log
    validation = p.record.result.validation
    checked = "" if validation is None else (" ✓検証" if validation.ok else " ✗検証")
    reason = f" | {log.reason.splitlines()[0]}" if log.reason else ""
    print(f"{head} | {log.status.value}{checked} | {p.record.wall_time_sec:.2f}s{reason}")


def main() -> None:
    # 端末の文字コード(Windows の cp932 など)によらず、記号(✓ など)を含む表示を UTF-8 で出す
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, help="実験の YAML(省略すると選ぶ)")
    parser.add_argument("--results", type=Path, default=RESULTS, help="結果の置き場所")
    parser.add_argument(
        "--rerun", action="store_true", help="結果があっても解き直す(ソルバーやコードを直したとき)"
    )
    args = parser.parse_args()
    experiment = load_experiment(args.config or choose_config())
    print(f"実験 {experiment.name}:{experiment.description}")
    run_experiment(experiment, args.results, report_progress, rerun=args.rerun)
    out_dir = results_dir(args.results, experiment)
    frame = to_frame(load_records(experiment, out_dir))
    frame.write_parquet(out_dir / "results.parquet")
    with pl.Config(
        tbl_hide_dataframe_shape=True, tbl_hide_column_data_types=True, fmt_str_lengths=40
    ):
        print(summary(frame))
    print(f"結果:{out_dir / 'results.parquet'}")


if __name__ == "__main__":
    main()
