"""RCPSP のテスト:ローダー(容量・時刻の上限)と Validator(定式化は tests/test_formulations.py)。"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.rcpsp.data_loaders.random import serial_schedule_makespan
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput

SPEC = get_problem("rcpsp")
CONSTRAINTS = ("precedence", "resource", "completion")
# 解説の例:配線 → 壁張り・配管 → 塗装、職人の上限 4
SMALL = RcpspInput(
    durations=[3, 4, 2, 2],
    demands=[[2], [3], [2], [2]],
    capacities=[4],
    successors=[[1, 2], [3], [3], []],
    horizon=11,
)


def test_random_loader_is_reproducible_and_horizon_is_feasible() -> None:
    loader = SPEC.loaders["random"]
    params = {"num_tasks": 15, "num_resources": 2}
    data = loader.load(params, 4)
    assert data == loader.load(params, 4)
    assert data.horizon == serial_schedule_makespan(
        data.durations, data.demands, data.capacities, data.successors
    )
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({**params, "typo": 1}, 4)


def test_serial_schedule_of_the_example_is_eleven() -> None:
    # 壁張り(3 人)と配管(2 人)は同時にできないので、配管は壁張りの後
    assert serial_schedule_makespan([3, 4, 2, 2], [[2], [3], [2], [2]], [4], SMALL.successors) == 11


def test_validator_reports_violations_and_terms() -> None:
    # 壁張りと配管が同時(職人 5 人)、塗装が配管の終了前
    bad = RcpspOutput(starts=[0, 3, 3, 6], makespan=8)
    result = SPEC.validator.validate(SMALL, bad, CONSTRAINTS, {"makespan": 8.0})
    by_name = {v.constraint for v in result.violations}
    assert by_name == {"precedence", "resource"}
    good = RcpspOutput(starts=[0, 3, 7, 9], makespan=11)
    assert SPEC.validator.validate(SMALL, good, CONSTRAINTS, {"makespan": 11.0}).ok
