"""基底クラスの手順のテスト:辞書式目的・時間制限の共有・打ち切り・構築時間の分離。"""

from __future__ import annotations

import pytest

from tests.common.fake_optimizer import FakeInput, FakeSingle, FakeStaged, Step
from wingbe.optimization.common.config import (
    OptimizationConfig,
    SolverName,
    TimelimitScope,
)
from wingbe.optimization.common.optimizer_base import StageOutcome
from wingbe.optimization.common.solve_log import OptimizationStatus as St

DATA = FakeInput(terms={"cost": 10.0, "delay": 3.0})
LEVELS = ({"cost": 1.0}, {"delay": 2.0, "cost": 0.5})


def config(
    timelimit: float = 10, scope: TimelimitScope = TimelimitScope.TOTAL, **kw: object
) -> OptimizationConfig:
    values: dict[str, object] = {
        "solver": SolverName.CBC,
        "timelimit": timelimit,
        "timelimit_scope": scope,
        "constraints": ("a",),
        "objective": LEVELS,
    }
    values.update(kw)
    return OptimizationConfig.model_validate(values)


def optimal(value: float) -> Step:
    return Step(StageOutcome(St.OPTIMAL, value, value))


def test_lexicographic_fixes_upper_level_with_tolerance() -> None:
    opt = FakeStaged(DATA, config(rel_tol=1e-3), [optimal(10.0), optimal(11.0)])
    output, log = opt.solve()
    assert log.status == St.OPTIMAL
    assert [s.status for s in log.stages] == [St.OPTIMAL, St.OPTIMAL]
    # 1 レベル目の目的(cost×1 = 10)を 10 + max(1e-6, 1e-3·10) で固定する
    [(fixed_value, upper)] = opt.record.fixes
    assert fixed_value == 10.0
    assert upper == pytest.approx(10.01)
    assert opt.record.constraints == ["a"]
    assert output is not None and output.stage == 2
    assert log.objective_terms == {"cost": 10.0, "delay": 3.0}


def test_total_scope_passes_remaining_time() -> None:
    first = Step(StageOutcome(St.OPTIMAL, 10.0, 10.0), duration=7.0)
    opt = FakeStaged(DATA, config(), [first, optimal(11.0)])
    _, log = opt.solve()
    assert opt.record.timelimits == [10.0, pytest.approx(3.0)]
    assert log.solve_time_sec == pytest.approx(8.0)


def test_total_scope_skips_levels_after_time_runs_out() -> None:
    first = Step(StageOutcome(St.FEASIBLE, 10.0, 8.0), duration=10.0)
    opt = FakeStaged(DATA, config(), [first])
    output, log = opt.solve()
    assert opt.record.stages == 1
    assert [(s.status, s.skipped) for s in log.stages] == [
        (St.FEASIBLE, False),
        (St.NOT_FOUND, True),
    ]
    # 1 レベル目の解は実行可能なので、全体は FEASIBLE で解も残る
    assert log.status == St.FEASIBLE
    assert output is not None
    # 解いていない 2 レベル目の項(delay)は申告しない
    assert log.objective_terms == {"cost": 10.0}


def test_per_priority_gives_each_level_full_time() -> None:
    first = Step(StageOutcome(St.FEASIBLE, 10.0, 8.0), duration=10.0)
    opt = FakeStaged(DATA, config(scope=TimelimitScope.PER_PRIORITY), [first, optimal(11.0)])
    _, log = opt.solve()
    assert opt.record.timelimits == [10.0, 10.0]
    assert log.status == St.FEASIBLE


def test_first_level_without_solution_stops_and_returns_no_output() -> None:
    opt = FakeStaged(DATA, config(), [Step(StageOutcome(St.NOT_FOUND))])
    output, log = opt.solve()
    assert output is None
    assert log.status == St.NOT_FOUND
    assert log.stages[1].skipped
    assert log.objective_terms == {}


def test_build_time_is_separate_from_solve_time() -> None:
    opt = FakeStaged(DATA, config(objective=(LEVELS[0],)), [optimal(10.0)], build_time=5.0)
    _, log = opt.solve()
    assert log.build_time_sec == pytest.approx(5.0)
    assert log.solve_time_sec == pytest.approx(1.0)
    # 構築の時間は時間制限から引かない
    assert opt.record.timelimits == [10.0]


def test_unknown_constraint_is_rejected() -> None:
    opt = FakeStaged(DATA, config(constraints=("a", "zzz")), [])
    with pytest.raises(ValueError, match="zzz"):
        opt.solve()


def test_single_level_optimizer_rejects_lexicographic_objective() -> None:
    _, log = FakeSingle(DATA, config(constraints=())).solve()
    assert log.status == St.ERROR
    assert log.reason is not None and "辞書式" in log.reason
