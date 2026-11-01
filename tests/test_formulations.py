"""全問題の全定式化のテスト:
- 制約・目的項の名前(_add_<名前>_constraint / _add_<名前>_objective)が Validator と一致する
- 小さなインスタンスを、使える全ソルバーで解き、最適で、Validator を通り、目的値の再計算が一致する
"""

from __future__ import annotations

from typing import Any

import pytest

from wingbe.optimization.common.config import ObjectiveLevel, OptimizationConfig, SolverName
from wingbe.optimization.common.problem_spec import Formulation, get_problem, problem_names
from wingbe.optimization.common.solve_log import OptimizationStatus
from wingbe.optimization.usecases.solve_usecase import SolveRequest, solve

# 問題ごとの、小さなインスタンス(ローダー random のパラメータ)と、確かめる目的
SMALL: dict[str, tuple[dict[str, Any], tuple[ObjectiveLevel, ...]]] = {
    "bin_packing": (
        {"num_items": 6, "capacity": 20, "min_size": 3, "max_size": 12},
        ({"num_bins": 1.0}, {"max_load": 1.0}),
    ),
    "transportation": ({"num_sources": 4, "num_sinks": 5}, ({"transport_cost": 1.0},)),
}


def cases() -> list[tuple[str, Formulation, SolverName]]:
    return [
        (name, formulation, solver)
        for name in problem_names()
        for formulation in get_problem(name).formulations.values()
        for solver in sorted(formulation.solvers)
    ]


def test_every_problem_has_a_small_instance() -> None:
    assert set(SMALL) == set(problem_names())


@pytest.mark.parametrize(
    ("problem", "formulation"),
    [(n, f) for n in problem_names() for f in get_problem(n).formulations.values()],
    ids=lambda v: v if isinstance(v, str) else v.id,
)
def test_names_match_validator(problem: str, formulation: Formulation) -> None:
    try:
        optimizer = formulation.load_optimizer()
    except ImportError as error:
        pytest.skip(str(error))
    validator = get_problem(problem).validator
    assert optimizer.constraint_names() == validator.constraint_names()
    assert optimizer.objective_names() == validator.term_names()


@pytest.mark.parametrize(
    ("problem", "formulation", "solver"),
    cases(),
    ids=[f"{f.id}-{s}" for _, f, s in cases()],
)
def test_small_instance_is_solved_and_validated(
    problem: str, formulation: Formulation, solver: SolverName
) -> None:
    params, objective = SMALL[problem]
    spec = get_problem(problem)
    config = OptimizationConfig(
        solver=solver, timelimit=20, constraints=spec.default_constraints, objective=objective
    )
    request = SolveRequest(
        problem=problem,
        formulation=formulation.id,
        loader="random",
        loader_params=params,
        seed=3,
        config=config,
    )
    result = solve(request)
    if result.log.status == OptimizationStatus.UNAVAILABLE:
        pytest.skip(result.log.reason or "")
    assert result.log.status == OptimizationStatus.OPTIMAL, result.log.reason
    assert result.validation is not None and result.validation.ok, result.validation
    assert set(result.log.objective_terms) == {name for level in objective for name in level}
    assert all(s.solver_time_sec is not None for s in result.log.stages)
