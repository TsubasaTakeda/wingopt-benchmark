"""ロットサイジングのテスト:ローダー・Validator と、弱い大きな M でも最適値が同じこと
(定式化の全ソルバーのテストは tests/test_formulations.py)。
"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.config import OptimizationConfig, SolverName
from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.lot_sizing.dtos import LotSizingInput, LotSizingOutput
from wingbe.optimization.usecases.solve_usecase import SolveRequest, solve

SPEC = get_problem("lot_sizing")
CONSTRAINTS = ("balance", "capacity", "setup")
OBJECTIVE = ({"setup_cost": 1.0, "holding_cost": 1.0},)
# 製品 1 つ、期間 2 つ。期間 0 にまとめて 2 期分を作る
SMALL = LotSizingInput(
    demands=[[3, 4]], setup_costs=[10], setup_times=[1], holding_costs=[2], capacities=[10, 10]
)


def test_random_loader_is_feasible_with_every_setup() -> None:
    loader = SPEC.loaders["random"]
    data = loader.load({"num_products": 4, "num_periods": 8}, 7)
    assert data == loader.load({"num_products": 4, "num_periods": 8}, 7)
    # 毎期全製品を段取りしても、期間 t までの容量の合計は需要の合計に足りる(前倒しで作れる)
    made, needed = 0.0, 0.0
    for t in range(8):
        made += data.capacities[t] - sum(data.setup_times)
        needed += sum(row[t] for row in data.demands)
        assert made >= needed
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({"num_products": 4, "num_periods": 8, "typo": 1}, 7)


def test_validator_reports_violations_and_terms() -> None:
    bad = LotSizingOutput(production=[[7, 0]], inventory=[[3, 0]], setups=[[False, False]])
    result = SPEC.validator.validate(SMALL, bad, CONSTRAINTS, OBJECTIVE[0])
    messages = [v.message for v in result.violations]
    # 期間 1 の釣り合い 3 ≠ 4、段取りせずに 7 を作った
    assert any("期間 1 の釣り合い" in m for m in messages)
    assert any("上限 0 を超える" in m for m in messages)
    assert result.objective_terms == {"setup_cost": 0.0, "holding_cost": 6.0}
    good = LotSizingOutput(production=[[7, 0]], inventory=[[4, 0]], setups=[[True, False]])
    # 段取り 10 + 在庫 2 × 4
    reported = {"setup_cost": 10.0, "holding_cost": 8.0}
    assert SPEC.validator.validate(SMALL, good, CONSTRAINTS, reported).ok


def test_big_m_gives_the_same_optimum() -> None:
    def optimum(setup: str) -> float | None:
        config = OptimizationConfig(
            solver=SolverName.HIGHS,
            timelimit=20,
            constraints=("balance", "capacity", setup),
            objective=OBJECTIVE,
        )
        request = SolveRequest(
            problem="lot_sizing",
            formulation="setup/highspy",
            loader="random",
            loader_params={"num_products": 3, "num_periods": 6},
            seed=1,
            config=config,
        )
        result = solve(request)
        assert result.log.status.is_optimal and result.validation is not None
        assert result.validation.ok
        return result.log.stages[0].value

    assert optimum("setup") == pytest.approx(optimum("setup_big_m"))
