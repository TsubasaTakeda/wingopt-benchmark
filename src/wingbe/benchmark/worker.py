"""子プロセスの入口:Run の JSON を読み、1 回分を解いて RunRecord を書く。

使い方:python -m wingbe.benchmark.worker <run.json> <実験の結果のディレクトリ>
ソルバーのログは logs/<key>.log、結果は runs/<key>.json に書く。関連:runner.py(起動する側)。
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

from wingbe.benchmark.experiment import Run
from wingbe.benchmark.records import RunRecord, environment, now, write_record
from wingbe.optimization.usecases.solve_usecase import solve


def run_paths(out_dir: Path, key: str) -> tuple[Path, Path]:
    """(結果の JSON, ソルバーのログ) の置き場所。"""
    return out_dir / "runs" / f"{key}.json", out_dir / "logs" / f"{key}.log"


def main(run_file: Path, out_dir: Path) -> None:
    run = Run.model_validate_json(run_file.read_text(encoding="utf-8"))
    record_path, log_path = run_paths(out_dir, run.key())
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.unlink(missing_ok=True)
    config = run.request.config.model_copy(update={"log_path": str(log_path)})
    request = run.request.model_copy(update={"config": config})
    started_at = now()
    start = time.perf_counter()
    result = solve(request)
    record = RunRecord(
        run=run,
        result=result,
        environment=environment(),
        started_at=started_at,
        wall_time_sec=time.perf_counter() - start,
    )
    write_record(record, record_path)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
