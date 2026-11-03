"""実験の実行:Run を 1 回ずつ子プロセス(worker.py)で解き、壁時計で強制終了を監視する。

結果のファイルが既にある Run は飛ばす(途中から再開できる)。rerun に挙げた方式の名前のパターン
(fnmatch。"*" なら全て)に合う Run だけは解き直す。強制終了・異常終了は ERROR の
RunRecord を書く。子プロセスはソルバーの外部プロセス(cbc.exe など)ごと終了させる。
関連:worker.py、records.py。
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path

from wingbe.benchmark.experiment import Experiment, Run, expand
from wingbe.benchmark.records import RunRecord, environment, now, read_record, write_record
from wingbe.benchmark.worker import run_paths
from wingbe.optimization.common.solve_log import OptimizationStatus, SolveLog
from wingbe.optimization.usecases.solve_usecase import SolveResult

WORKER = [sys.executable, "-m", "wingbe.benchmark.worker"]
# 強制終了・異常終了のときに残す標準エラーの末尾の文字数
STDERR_TAIL = 2000


@dataclass
class Progress:
    index: int
    total: int
    run: Run
    record: RunRecord | None
    # 既に結果があって飛ばした
    skipped: bool


def results_dir(root: Path, experiment: Experiment) -> Path:
    return root / experiment.name


def run_experiment(
    experiment: Experiment,
    root: Path,
    on_progress: Callable[[Progress], None] = lambda _: None,
    worker: Sequence[str] = WORKER,
    rerun: Sequence[str] = (),
) -> list[RunRecord]:
    """全 Run を順に解く。方式の名前が rerun のパターンに合う Run は、結果があっても解き直す。"""
    out_dir = results_dir(root, experiment)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "experiment.json").write_text(experiment.model_dump_json(indent=2), "utf-8")
    runs = expand(experiment)
    records: list[RunRecord] = []
    for index, run in enumerate(runs, start=1):
        record_path, _ = run_paths(out_dir, run.key())
        again = any(fnmatchcase(run.variant, pattern) for pattern in rerun)
        skipped = record_path.exists() and not again
        record = read_record(record_path) if skipped else run_one(run, out_dir, worker)
        records.append(record)
        on_progress(Progress(index, len(runs), run, record, skipped))
    return records


def run_one(run: Run, out_dir: Path, worker: Sequence[str] = WORKER) -> RunRecord:
    key = run.key()
    record_path, _ = run_paths(out_dir, key)
    pending = out_dir / "pending" / f"{key}.json"
    pending.parent.mkdir(parents=True, exist_ok=True)
    pending.write_text(run.model_dump_json(), encoding="utf-8")
    started_at = now()
    start = time.perf_counter()
    proc = subprocess.Popen(
        [*worker, str(pending), str(out_dir)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        # ソルバーの外部プロセスごと終了できるよう、新しいプロセスグループで起動する
        creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
        start_new_session=sys.platform != "win32",
    )
    try:
        _, stderr = proc.communicate(timeout=run.wall_limit_sec)
        reason = (
            None if proc.returncode == 0 else f"子プロセスが異常終了(終了コード {proc.returncode})"
        )
    except subprocess.TimeoutExpired:
        _kill_tree(proc)
        _, stderr = proc.communicate()
        reason = f"強制終了:壁時計 {run.wall_limit_sec:.0f} 秒を超えた"
    pending.unlink(missing_ok=True)
    if reason is None and record_path.exists():
        return read_record(record_path)
    record = RunRecord(
        run=run,
        result=SolveResult(log=SolveLog.failed(OptimizationStatus.ERROR, reason or "結果が無い")),
        environment=environment(),
        started_at=started_at,
        wall_time_sec=time.perf_counter() - start,
        stderr_tail=(stderr or "")[-STDERR_TAIL:] or None,
    )
    write_record(record, record_path)
    return record


def _kill_tree(proc: subprocess.Popen[str]) -> None:
    """子プロセスと、その子(ソルバーの外部プロセス)をまとめて終了させる。"""
    if sys.platform == "win32":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            capture_output=True,
            check=False,
        )
    else:
        os.killpg(proc.pid, signal.SIGKILL)
    proc.kill()
