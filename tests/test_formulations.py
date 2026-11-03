"""全問題の全定式化のテスト:
- 制約・目的項の名前(_add_<名前>_constraint / _add_<名前>_objective)が Validator と一致する
- 全問題が全モデラーの定式化を持つ
- 小さなインスタンスを全ソルバーで解き、最適で、Validator を通り、目的値の再計算が一致する
  (LP 専用のソルバーが整数変数を断る UNSUPPORTED は正しい結果として認める)
"""

from __future__ import annotations

from typing import Any

import pytest

from wingbe.optimization.common.config import (
    ModelerName,
    ObjectiveLevel,
    OptimizationConfig,
    SolverName,
)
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
    "production_planning": (
        {"num_products": 4, "num_periods": 6, "num_resources": 2},
        ({"production_cost": 1.0, "holding_cost": 1.0, "shortage_cost": 1.0},),
    ),
    "blending": ({"num_ingredients": 12, "num_nutrients": 4}, ({"ingredient_cost": 1.0},)),
    "facility_location": (
        {"num_facilities": 4, "num_customers": 8},
        ({"fixed_cost": 1.0, "transport_cost": 1.0},),
    ),
    "multi_knapsack": ({"num_items": 12, "num_resources": 3}, ({"total_value": -1.0},)),
    "set_cover": (
        {"num_elements": 15, "num_sets": 30, "density": 0.15},
        ({"set_cost": 1.0},),
    ),
    "generalized_assignment": ({"num_agents": 3, "num_jobs": 8}, ({"assignment_cost": 1.0},)),
    "lot_sizing": (
        {"num_products": 3, "num_periods": 5},
        ({"setup_cost": 1.0, "holding_cost": 1.0},),
    ),
}
# LP 専用のソルバー(整数変数を持つモデルでは UNSUPPORTED になるのが正しい)
LP_ONLY = {SolverName.WINGOPT_LP, SolverName.GLOP, SolverName.PDLP, SolverName.CLP}
# 近似解を返すソルバー。PDLP は一次法で精度が 1e-4 程度のため、Validator の許容誤差(1e-6)の
# 違反は起こりうる(ベンチの結果では違反として残す)。ここでは目的値の再計算の一致だけを確かめる
APPROXIMATE = {SolverName.PDLP}
# どの問題も、全モデラーの定式化を持つ(向き不向きに関わらず全ソルバーで比べるため)
MODELERS = set(ModelerName) - {ModelerName.FAKE}


def cases() -> list[tuple[str, Formulation, SolverName]]:
    return [
        (name, formulation, solver)
        for name in problem_names()
        for formulation in get_problem(name).formulations.values()
        for solver in sorted(formulation.solvers)
    ]


def test_every_problem_has_a_small_instance() -> None:
    assert set(SMALL) == set(problem_names())


@pytest.mark.parametrize("problem", problem_names())
def test_every_problem_covers_every_modeler(problem: str) -> None:
    modelers = {f.modeler for f in get_problem(problem).formulations.values()}
    assert modelers == MODELERS, f"足りないモデラー: {sorted(MODELERS - modelers)}"


@pytest.mark.parametrize(
    ("problem", "formulation"),
    [(n, f) for n in problem_names() for f in get_problem(n).formulations.values()],
    ids=lambda v: v if isinstance(v, str) else v.id,
)
def test_names_match_validator(problem: str, formulation: Formulation) -> None:
    if formulation.unsupported is not None:
        pytest.skip(f"表せない定式化: {formulation.unsupported}")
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
    if result.log.status == OptimizationStatus.UNSUPPORTED:
        # LP 専用のソルバーが整数変数を断る、またはそのモデラーで表せない定式化なら正しい
        assert solver in LP_ONLY or formulation.unsupported is not None, result.log.reason
        return
    assert result.log.status.is_optimal, result.log.reason
    assert result.validation is not None
    if solver in APPROXIMATE:
        assert not result.validation.objective_mismatches, result.validation
    else:
        assert result.validation.ok, result.validation
    assert set(result.log.objective_terms) == {name for level in objective for name in level}
    assert all(s.solver_time_sec is not None for s in result.log.stages)
