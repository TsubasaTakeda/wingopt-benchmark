"""結果の集計:runs/*.json → results.parquet(1 行 = 1 回)と、比べるための指標。

「解けた」= 時間制限内に OPTIMAL(丸め誤差を申告した OPTIMAL_INEXACT を含む)で、Validator が
実行可能と判定した回(時間制限を超えて解いた回は数えない)。
指標(docs/design.md 3.9):解けた数、時間のシフト付き幾何平均、ギャップ、
主ギャップ積分、最初の暫定解までの時間、正しさ。
値・限界・ギャップは最優先のレベルのもの。名前(variant・instance)は今の実験の定義から付け直す。
関連:runner.py、reporting/。
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Sequence
from pathlib import Path

import polars as pl

from wingbe.benchmark.experiment import Experiment, expand
from wingbe.benchmark.records import RunRecord, read_record
from wingbe.benchmark.worker import run_paths
from wingbe.optimization.common.solve_log import LogRow

TIME_SHIFT_SEC = 10.0


def load_records(experiment: Experiment, out_dir: Path) -> list[RunRecord]:
    """今の実験の定義にある Run のうち、結果があるもの(名前は今の定義のものに付け直す)。"""
    records: list[RunRecord] = []
    for run in expand(experiment):
        path, _ = run_paths(out_dir, run.key())
        if path.exists():
            record = read_record(path)
            records.append(record.model_copy(update={"run": run}))
    return records


def to_frame(records: Sequence[RunRecord]) -> pl.DataFrame:
    best = best_known(records)
    rows = [_row(record, best) for record in records]
    return pl.DataFrame(rows, infer_schema_length=None)


def write_parquet(experiment: Experiment, out_dir: Path) -> Path:
    path = out_dir / "results.parquet"
    to_frame(load_records(experiment, out_dir)).write_parquet(path)
    return path


def instance_key(record: RunRecord) -> tuple[int, int]:
    """同じ入力を表す組(インスタンス, seed)。"""
    return record.run.instance_index, record.run.request.seed


def best_known(records: Iterable[RunRecord]) -> dict[tuple[int, int], float]:
    """入力ごとの、検証を通った解のうち最良の値(最優先のレベル)。"""
    best: dict[tuple[int, int], float] = {}
    for record in records:
        value = _first_value(record)
        if value is not None and _feasible(record):
            key = instance_key(record)
            best[key] = min(value, best.get(key, math.inf))
    return best


# 時間制限を超えたとみなすまでの余裕(時計の測り方の違いを許す)
TIMELIMIT_SLACK = 1.05


def within_timelimit(record: RunRecord) -> bool:
    """求解の時間(壁時計)が時間制限(per_priority ならレベルの数の倍)以内か。"""
    config = record.run.request.config
    levels = len(config.objective) if config.timelimit_scope == "per_priority" else 1
    return record.result.log.solve_time_sec <= config.timelimit * levels * TIMELIMIT_SLACK


def _first_value(record: RunRecord) -> float | None:
    stages = record.result.log.stages
    return stages[0].value if stages else None


def _feasible(record: RunRecord) -> bool:
    validation = record.result.validation
    return validation is not None and validation.feasible


def _row(record: RunRecord, best: dict[tuple[int, int], float]) -> dict[str, object]:
    run, result = record.run, record.result
    log, config = result.log, run.request.config
    first = log.stages[0] if log.stages else None
    validation = result.validation
    within = within_timelimit(record)
    solved = log.status.is_optimal and _feasible(record) and within
    known = best.get(instance_key(record))
    return {
        "key": run.key(),
        "variant": run.variant,
        "formulation": run.request.formulation,
        "solver": config.solver.value,
        "instance": run.instance_label,
        "instance_index": run.instance_index,
        "seed": run.request.seed,
        "repeat": run.repeat_index,
        **{f"size_{k}": v for k, v in result.size.items()},
        "status": log.status.value,
        # 時間制限を守ったか(時間制限を受け付けないソルバーが超えて解いた回は、解けた数に入れない)
        "within_timelimit": within,
        "solved": solved,
        "feasible": _feasible(record),
        "num_violations": len(validation.violations) if validation else None,
        "num_mismatches": len(validation.objective_mismatches) if validation else None,
        "value": first.value if first else None,
        "bound": first.bound if first else None,
        "gap": first.gap if first else None,
        "best_known": known,
        "primal_integral": primal_integral(
            first.rows if first else [],
            known,
            config.timelimit,
            first.solve_time_sec if first else 0,
        ),
        # 最初の暫定解が見つかった時間(1 段目。経過の記録に暫定値が無ければ None)
        "first_solution_sec": first_solution_time(first.rows if first else []),
        "build_time_sec": log.build_time_sec,
        "solve_time_sec": log.solve_time_sec,
        "time_sec": log.solve_time_sec if solved else config.timelimit,
        # ソルバー自身が報告した時間の合計(モデルの受け渡しを含まない。取れなければ None)
        "solver_time_sec": _total(s.solver_time_sec for s in log.stages),
        "iterations": _total(s.iterations for s in log.stages),
        # 分枝限定法のノード数の合計(MIP だけ。取れなければ None)
        "nodes": _total(s.nodes for s in log.stages),
        "wall_time_sec": record.wall_time_sec,
        "timelimit_sec": config.timelimit,
        "num_vars": log.num_vars,
        "num_constraints": log.num_constraints,
        "objective_terms": json.dumps(log.objective_terms, ensure_ascii=False),
        "metrics": json.dumps(result.metrics, ensure_ascii=False),
        "reason": log.reason,
    }


def _total(values: Iterable[float | None]) -> float | None:
    """全て分かっていれば合計、1 つでも分からなければ(または空なら)None。"""
    data = list(values)
    known = [v for v in data if v is not None]
    return sum(known) if data and len(known) == len(data) else None


def shifted_geomean(values: Iterable[float], shift: float = TIME_SHIFT_SEC) -> float:
    """Π(v + shift)^(1/n) − shift。"""
    data = list(values)
    if not data:
        return math.nan
    return math.exp(sum(math.log(v + shift) for v in data) / len(data)) - shift


def primal_gap(value: float | None, best: float) -> float:
    """Berthold の主ギャップ:解が無ければ 1、符号が違えば 1、それ以外は |v − b| / max(|v|, |b|)。"""
    if value is None or value * best < 0:
        return 1.0
    if value == best:
        return 0.0
    return abs(value - best) / max(abs(value), abs(best))


def primal_integral(
    rows: Sequence[LogRow], best: float | None, timelimit: float, end: float
) -> float | None:
    """主ギャップ(暫定値の階段関数)を [0, timelimit] で積分する。早く良い解を出すほど小さい。

    求解を end 秒で終えたあとは、最後の暫定値のまま timelimit まで続くとみなす。
    """
    if best is None:
        return None
    points = sorted((r.time_sec, r.objective) for r in rows if r.objective is not None)
    total, last_time, gap = 0.0, 0.0, 1.0
    for t, value in points:
        t = min(t, end, timelimit)
        total += gap * (t - last_time)
        last_time, gap = t, primal_gap(value, best)
    return total + gap * (timelimit - last_time)


def first_solution_time(rows: Sequence[LogRow]) -> float | None:
    """経過の記録のうち、暫定値を持つ最初の行の時間(無ければ None)。"""
    times = [r.time_sec for r in rows if r.objective is not None]
    return min(times) if times else None


def summary(frame: pl.DataFrame) -> pl.DataFrame:
    """方式ごとの要約:回数・解けた数・時間のシフト付き幾何平均・平均ギャップ・正しさの食い違い。"""
    groups = []
    for (variant,), part in frame.group_by(["variant"], maintain_order=True):
        groups.append(
            {
                "variant": variant,
                "runs": part.height,
                "solved": int(part["solved"].sum()),
                "time_sgm_sec": shifted_geomean(part["time_sec"].to_list()),
                # 解けたものだけの、ソルバーが報告した時間(LP の速さの比較に使う)
                "solver_time_sgm_sec": shifted_geomean(
                    part.filter(pl.col("solved"))["solver_time_sec"].drop_nulls().to_list()
                ),
                "mean_iterations": part["iterations"].drop_nulls().mean(),
                "mean_gap": part["gap"].drop_nulls().mean(),
                "violations": int(part["num_violations"].fill_null(0).sum()),
                "mismatches": int(part["num_mismatches"].fill_null(0).sum()),
            }
        )
    return pl.DataFrame(groups)
