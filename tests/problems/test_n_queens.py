"""n クイーン問題のテスト:ローダーと Validator(定式化は tests/test_formulations.py)。"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.n_queens.dtos import QueensInput, QueensOutput

SPEC = get_problem("n_queens")
CONSTRAINTS = ("column", "diagonal")
# 4 × 4 の盤。費用は (行 + 列)
SMALL = QueensInput(costs=[[i + j for j in range(4)] for i in range(4)])


def test_random_loader_is_reproducible() -> None:
    loader = SPEC.loaders["random"]
    data = loader.load({"n": 8, "max_cost": 5}, 1)
    assert data == loader.load({"n": 8, "max_cost": 5}, 1)
    assert data.has_costs and all(0 <= c <= 5 for row in data.costs for c in row)
    assert not loader.load({"n": 8}, 1).has_costs
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({"n": 8, "typo": 1}, 1)


def test_diagonals_cover_every_line_with_two_or_more_cells() -> None:
    # 4 × 4 の盤では、2 マス以上の斜めの線は 2 方向 × 5 本
    lines = SMALL.diagonals()
    assert len(lines) == 10
    assert [(0, 0), (1, 1), (2, 2), (3, 3)] in lines


def test_validator_reports_violations_and_terms() -> None:
    # 列 1 に 2 つ、(0, 0) と (1, 1) が斜めに並ぶ
    bad = QueensOutput(column_of_row=[0, 1, 1, 3])
    result = SPEC.validator.validate(SMALL, bad, CONSTRAINTS, {"placement_cost": 9.0})
    messages = [v.message for v in result.violations]
    assert "列 1 にクイーンが 2 個" in messages
    assert any("右下がりの斜め(列 − 行 = 0)" in m for m in messages)
    assert result.objective_terms == {"placement_cost": 0 + 2 + 3 + 6}
    good = QueensOutput(column_of_row=[1, 3, 0, 2])
    reported = {"placement_cost": float(1 + 4 + 2 + 5)}
    assert SPEC.validator.validate(SMALL, good, CONSTRAINTS, reported).ok
