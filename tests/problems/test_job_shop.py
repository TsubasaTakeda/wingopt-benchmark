"""ジョブショップスケジューリング問題のテスト:ローダーと Validator。

定式化は tests/test_formulations.py。
"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.job_shop.dtos import JobShopInput, JobShopOutput

SPEC = get_problem("job_shop")
CONSTRAINTS = ("precedence", "no_overlap", "completion")
# 解説の例:部品 0 は機械 0 → 1 → 2、部品 1 は機械 1 → 0 → 2
SMALL = JobShopInput(machines=[[0, 1, 2], [1, 0, 2]], durations=[[3, 2, 2], [4, 1, 3]])


def test_random_loader_visits_every_machine_once() -> None:
    loader = SPEC.loaders["random"]
    data = loader.load({"num_jobs": 4, "num_machines": 3}, 5)
    assert data == loader.load({"num_jobs": 4, "num_machines": 3}, 5)
    assert all(sorted(row) == [0, 1, 2] for row in data.machines)
    assert all(1 <= p <= 99 for row in data.durations for p in row)
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({"num_jobs": 4, "num_machines": 3, "typo": 1}, 5)


def test_machine_pairs_are_operations_on_the_same_machine() -> None:
    assert SMALL.machine_pairs() == [((0, 0), (1, 1)), ((0, 1), (1, 0)), ((0, 2), (1, 2))]
    assert SMALL.horizon == 15


def test_validator_reports_violations_and_terms() -> None:
    # 部品 0 の穴あけが切断の終了前、機械 1 で 2 つが重なる、makespan 10 を超える
    bad = JobShopOutput(starts=[[0, 2, 6], [0, 4, 8]], makespan=10)
    result = SPEC.validator.validate(SMALL, bad, CONSTRAINTS, {"makespan": 10.0})
    by_name = {v.constraint for v in result.violations}
    assert by_name == {"precedence", "no_overlap", "completion"}
    assert result.objective_terms == {"makespan": 10.0}
    good = JobShopOutput(starts=[[0, 4, 6], [0, 4, 8]], makespan=11)
    assert SPEC.validator.validate(SMALL, good, CONSTRAINTS, {"makespan": 11.0}).ok
