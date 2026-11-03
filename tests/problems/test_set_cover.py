"""集合被覆問題のテスト:ローダーと Validator(定式化のテストは tests/test_formulations.py)。"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.set_cover.data_loaders.random import MIN_COVERING
from wingbe.optimization.problems.set_cover.dtos import SetCoverInput, SetCoverOutput

SPEC = get_problem("set_cover")
# 要素 4 つ、集合 3 つ。集合 0 と 1 で全てを覆う
SMALL = SetCoverInput(num_elements=4, costs=[3, 2, 4], sets=[[0, 1], [2, 3], [1, 2]])


def test_random_loader_covers_every_element_twice() -> None:
    loader = SPEC.loaders["random"]
    data = loader.load({"num_elements": 40, "num_sets": 60}, 2)
    assert data == loader.load({"num_elements": 40, "num_sets": 60}, 2)
    assert all(len(covering) >= MIN_COVERING for covering in data.sets_covering)
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({"num_elements": 40, "num_sets": 60, "typo": 1}, 2)


def test_input_rejects_uncoverable_elements() -> None:
    with pytest.raises(ValueError, match=r"実行不能"):
        SetCoverInput(num_elements=3, costs=[1.0], sets=[[0, 1]])


def test_validator_reports_violations_and_terms() -> None:
    bad = SetCoverOutput(chosen=[True, False, False])
    result = SPEC.validator.validate(SMALL, bad, ("cover",), {"set_cost": 3.0})
    assert len(result.violations) == 2
    assert result.objective_terms == {"set_cost": 3.0}
    good = SetCoverOutput(chosen=[True, True, False])
    assert SPEC.validator.validate(SMALL, good, ("cover",), {"set_cost": 5.0}).ok
