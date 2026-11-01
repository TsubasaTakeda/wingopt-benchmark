"""箱詰め問題のテスト:ローダー・Validator と、全定式化が小さなインスタンスで検証を通ること。"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.config import MODELER_SOLVERS, OptimizationConfig
from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.common.solve_log import OptimizationStatus
from wingbe.optimization.problems.bin_packing.data_loaders.random import first_fit_decreasing
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput
from wingbe.optimization.usecases.solve_usecase import SolveRequest, solve

SPEC = get_problem("bin_packing")
CONSTRAINTS = ("item_is_assigned", "capacity")
# 容量 10、大きさ (6, 5, 4, 3, 2) の最適解は箱 2 つで、最大の積載量は 10
SMALL = BinPackingInput(capacity=10, sizes=[6, 5, 4, 3, 2], max_bins=3)


def test_first_fit_decreasing_gives_an_upper_bound() -> None:
    assert first_fit_decreasing([6, 5, 4, 3, 2], 10) == 2
    assert first_fit_decreasing([7, 7, 7], 10) == 3


def test_random_loader_is_reproducible() -> None:
    loader = SPEC.loaders["random"]
    assert loader.load({"num_items": 8}, 1) == loader.load({"num_items": 8}, 1)
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({"num_items": 8, "typo": 1}, 1)


def test_validator_reports_violations_and_terms() -> None:
    bad = BinPackingOutput(bin_of_item=[0, 0, 1, 1, 5])
    result = SPEC.validator.validate(SMALL, bad, CONSTRAINTS, {"num_bins": 2.0})
    messages = [v.message for v in result.violations]
    assert any("範囲外" in m for m in messages)
    assert any("容量" in m for m in messages)
    # 使った箱は 0・1・5 の 3 つ
    assert result.objective_terms == {"num_bins": 3.0}
    assert not result.ok


@pytest.mark.parametrize("formulation_id", sorted(SPEC.formulations))
def test_formulation_passes_validator_on_small_instance(formulation_id: str) -> None:
    formulation = SPEC.formulations[formulation_id]
    for solver in sorted(MODELER_SOLVERS[formulation.modeler]):
        config = OptimizationConfig(
            solver=solver,
            timelimit=20,
            constraints=CONSTRAINTS,
            objective=({"num_bins": 1.0}, {"max_load": 1.0}),
        )
        request = SolveRequest(
            problem="bin_packing",
            formulation=formulation_id,
            loader="random",
            loader_params={"num_items": 6, "capacity": 20, "min_size": 3, "max_size": 12},
            seed=3,
            config=config,
        )
        result = solve(request)
        if result.log.status == OptimizationStatus.UNAVAILABLE:
            pytest.skip(result.log.reason or "")
        assert result.log.status == OptimizationStatus.OPTIMAL, result.log.reason
        assert result.validation is not None and result.validation.ok, result.validation
        assert set(result.log.objective_terms) == {"num_bins", "max_load"}
        assert all(row.time_sec >= 0 for s in result.log.stages for row in s.rows)
