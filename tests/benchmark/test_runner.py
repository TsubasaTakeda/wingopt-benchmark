"""実行のテスト:子プロセスで解いて 1 回 = 1 ファイルで残ること、再開、強制終了、集計。"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from wingbe.benchmark.experiment import Experiment
from wingbe.benchmark.results import (
    first_solution_time,
    load_records,
    primal_integral,
    shifted_geomean,
    to_frame,
)
from wingbe.benchmark.runner import Progress, results_dir, run_experiment
from wingbe.optimization.common.solve_log import LogRow

EXPERIMENT = Experiment.model_validate(
    {
        "name": "runner_test",
        "problem": "bin_packing",
        "run": {"timelimit": 10, "seeds": [0, 1], "grace_sec": 60},
        "instances": [{"loader": "random", "params": {"num_items": 5}}],
        "variants": [{"name": "cbc", "formulation": "assignment/pulp", "solver": "cbc"}],
    }
)


def test_runs_are_saved_and_resumed(tmp_path: Path) -> None:
    records = run_experiment(EXPERIMENT, tmp_path)
    assert [r.result.log.status.value for r in records] == ["optimal", "optimal"]
    assert all(r.result.validation is not None and r.result.validation.ok for r in records)
    assert records[0].environment.packages["pulp"] is not None
    runs_dir = results_dir(tmp_path, EXPERIMENT) / "runs"
    files = sorted(runs_dir.glob("*.json"))
    assert len(files) == 2
    # 1 つ消して再実行すると、消したものだけを解き直す
    files[0].unlink()
    seen: list[Progress] = []
    run_experiment(EXPERIMENT, tmp_path, seen.append)
    assert sorted(p.skipped for p in seen) == [False, True]
    # 方式の名前のパターンに合うものだけを解き直す
    seen.clear()
    run_experiment(EXPERIMENT, tmp_path, seen.append, rerun=["wingopt*"])
    assert [p.skipped for p in seen] == [True, True]
    seen.clear()
    run_experiment(EXPERIMENT, tmp_path, seen.append, rerun=["c*"])
    assert [p.skipped for p in seen] == [False, False]

    frame = to_frame(load_records(EXPERIMENT, results_dir(tmp_path, EXPERIMENT)))
    assert frame.height == 2
    assert frame["solved"].all()
    assert frame["primal_integral"].max() is not None


def test_hanging_worker_is_killed_and_recorded_as_error(tmp_path: Path) -> None:
    raw = EXPERIMENT.model_dump(mode="json")
    raw["run"].update({"timelimit": 0.5, "seeds": [0], "grace_sec": 0.5})
    experiment = Experiment.model_validate(raw)
    hang = [sys.executable, "-c", "import time; time.sleep(60)"]
    [record] = run_experiment(experiment, tmp_path, worker=hang)
    assert record.result.log.status.value == "error"
    assert record.result.log.reason is not None and "強制終了" in record.result.log.reason
    assert record.wall_time_sec < 30


def test_crashing_worker_is_recorded_as_error(tmp_path: Path) -> None:
    crash = [sys.executable, "-c", "import sys; sys.stderr.write('boom'); sys.exit(3)"]
    [record, _] = run_experiment(EXPERIMENT, tmp_path, worker=crash)
    assert record.result.log.reason is not None and "終了コード 3" in record.result.log.reason
    assert record.stderr_tail == "boom"


def test_shifted_geomean() -> None:
    assert shifted_geomean([0.0, 0.0]) == pytest.approx(0.0)
    assert shifted_geomean([90.0], shift=10) == pytest.approx(90.0)
    assert shifted_geomean([0.0, 30.0], shift=10) == pytest.approx(10.0)


def test_primal_integral_rewards_early_good_solutions() -> None:
    def row(t: float, value: float) -> LogRow:
        return LogRow(time_sec=t, objective=value, bound=None, source="callback")

    early = primal_integral([row(1, 10)], best=10, timelimit=10, end=1)
    late = primal_integral([row(1, 20), row(8, 10)], best=10, timelimit=10, end=8)
    # 早い方:1 秒まで解なし(ギャップ 1)→ 以後 0
    assert early == pytest.approx(1.0)
    # 遅い方:1 秒まで 1、1〜8 秒は 0.5
    assert late == pytest.approx(1.0 + 0.5 * 7)
    assert primal_integral([], best=None, timelimit=10, end=0) is None


def test_first_solution_time_skips_rows_without_a_value() -> None:
    rows = [
        LogRow(time_sec=0.5, objective=None, bound=3.0, source="callback"),
        LogRow(time_sec=2.0, objective=9.0, bound=3.0, source="callback"),
        LogRow(time_sec=4.0, objective=7.0, bound=5.0, source="callback"),
    ]
    assert first_solution_time(rows) == pytest.approx(2.0)
    assert first_solution_time(rows[:1]) is None
