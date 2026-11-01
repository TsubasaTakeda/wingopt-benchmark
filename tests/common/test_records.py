"""記録と検証の型のテスト:SolveLog の JSON 往復・全体の状態の決め方・目的値の突き合わせ。"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from tests.common.fake_optimizer import FakeInput, FakeOutput
from wingbe.optimization.common.config import OptimizationConfig, SolverName
from wingbe.optimization.common.solve_log import LogRow, SolveLog, StageLog, combine_status
from wingbe.optimization.common.solve_log import OptimizationStatus as St
from wingbe.optimization.common.validator_base import ValidatorBase


def stage(status: St, priority: int = 0) -> StageLog:
    return StageLog(priority=priority, objective={"x": 1.0}, status=status)


def test_solve_log_round_trips_through_json() -> None:
    row = LogRow(time_sec=0.5, objective=3.0, bound=None, source="callback")
    log = SolveLog(status=St.OPTIMAL, stages=[stage(St.OPTIMAL)], objective_terms={"x": 3.0})
    log.stages[0].rows.append(row)
    assert SolveLog.from_json(log.to_json()) == log


@pytest.mark.parametrize(
    ("statuses", "expected"),
    [
        ([St.OPTIMAL, St.OPTIMAL_INEXACT], St.OPTIMAL_INEXACT),
        ([St.OPTIMAL_INEXACT, St.NOT_FOUND], St.FEASIBLE),
        ([St.OPTIMAL, St.OPTIMAL], St.OPTIMAL),
        ([St.OPTIMAL, St.NOT_FOUND], St.FEASIBLE),
        ([St.INFEASIBLE], St.INFEASIBLE),
        ([St.OPTIMAL, St.ERROR], St.ERROR),
        ([], St.ERROR),
    ],
)
def test_combine_status(statuses: list[St], expected: St) -> None:
    assert combine_status([stage(s, k) for k, s in enumerate(statuses)]) == expected


def test_gap_uses_max_one_denominator() -> None:
    s = StageLog(priority=0, objective={}, status=St.FEASIBLE, value=0.5, bound=0.0)
    assert s.gap == pytest.approx(0.5)


def test_config_rejects_empty_level_and_unknown_key() -> None:
    base = {"solver": SolverName.CBC, "timelimit": 1, "constraints": ()}
    with pytest.raises(ValidationError):
        OptimizationConfig.model_validate({**base, "objective": ({},)})
    with pytest.raises(ValidationError):
        OptimizationConfig.model_validate({**base, "objective": ({"x": 1},), "typo": 1})


class StageValidator(ValidatorBase[FakeInput, FakeOutput]):
    def _check_positive_constraint(self, data: FakeInput, output: FakeOutput) -> list[str]:
        return [] if output.stage > 0 else ["stage は正"]

    def _compute_x_objective(self, data: FakeInput, output: FakeOutput) -> float:
        return float(output.stage)


def test_validator_detects_violation_and_objective_mismatch() -> None:
    data = FakeInput(terms={})
    good = StageValidator().validate(data, FakeOutput(stage=2), ("positive",), {"x": 2.0})
    assert good.ok
    bad = StageValidator().validate(data, FakeOutput(stage=0), ("positive",), {"x": 1.0})
    assert not bad.feasible
    assert [m.term for m in bad.objective_mismatches] == ["x"]
    assert bad.objective_terms == {"x": 0.0}
