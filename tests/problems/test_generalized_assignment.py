"""一般化割当問題のテスト:ローダーと Validator(定式化のテストは tests/test_formulations.py)。"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.generalized_assignment.dtos import GapInput, GapOutput

SPEC = get_problem("generalized_assignment")
CONSTRAINTS = ("job_is_assigned", "capacity")
# 担当 2 人、仕事 3 つ
SMALL = GapInput(costs=[[4, 6, 5], [3, 8, 2]], resources=[[5, 4, 6], [7, 3, 5]], capacities=[10, 9])


def test_random_loader_is_feasible_by_construction() -> None:
    loader = SPEC.loaders["random"]
    data = loader.load({"num_agents": 4, "num_jobs": 20}, 5)
    assert data == loader.load({"num_agents": 4, "num_jobs": 20}, 5)
    # 仕事を資源の最も少ない担当に割り当てた解は、容量に収まる
    lightest = [min(range(4), key=lambda i, j=j: data.resources[i][j]) for j in range(20)]
    result = SPEC.validator.validate(
        data, GapOutput(agent_of_job=lightest), CONSTRAINTS, {"assignment_cost": 1.0}
    )
    assert result.feasible
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({"num_agents": 4, "num_jobs": 20, "typo": 1}, 5)


def test_validator_reports_violations_and_terms() -> None:
    bad = GapOutput(agent_of_job=[0, 0, -1])
    result = SPEC.validator.validate(SMALL, bad, CONSTRAINTS, {"assignment_cost": 1.0})
    messages = [v.message for v in result.violations]
    assert any("範囲外" in m for m in messages)
    # 割り当てた仕事 0・1 の費用 4 + 6
    assert result.objective_terms == {"assignment_cost": 10.0}
    over = GapOutput(agent_of_job=[0, 0, 0])
    messages = [v.message for v in SPEC.validator.validate(SMALL, over, CONSTRAINTS, {}).violations]
    assert messages == ["担当 0 の資源 15 が容量 10 を超える"]
