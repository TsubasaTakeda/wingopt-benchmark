"""多次元ナップサック問題のテスト:ローダーと Validator(定式化は tests/test_formulations.py)。"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput

SPEC = get_problem("multi_knapsack")
# 資源 2 つ、品物 3 つ。品物 0 と 2 を選ぶと資源 0 が 9 > 8 で超える
SMALL = KnapsackInput(values=[10, 7, 4], weights=[[5, 3, 4], [1, 6, 2]], capacities=[8, 7])


def test_random_loader_is_reproducible_and_integral() -> None:
    loader = SPEC.loaders["random"]
    data = loader.load({"num_items": 10, "num_resources": 3}, 1)
    assert data == loader.load({"num_items": 10, "num_resources": 3}, 1)
    assert all(float(v).is_integer() for v in data.values + data.capacities)
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({"num_items": 10, "num_resources": 3, "typo": 1}, 1)


def test_validator_reports_violations_and_terms() -> None:
    bad = KnapsackOutput(chosen=[True, False, True])
    result = SPEC.validator.validate(SMALL, bad, ("capacity",), {"total_value": 14.0})
    assert [v.message for v in result.violations] == ["資源 0 の使用量 9 が容量 8 を超える"]
    assert result.objective_terms == {"total_value": 14.0}
    good = KnapsackOutput(chosen=[True, True, False])
    assert SPEC.validator.validate(SMALL, good, ("capacity",), {"total_value": 17.0}).ok
