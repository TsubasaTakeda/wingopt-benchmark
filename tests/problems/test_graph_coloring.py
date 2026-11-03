"""グラフ彩色問題のテスト:ローダーと Validator(定式化は tests/test_formulations.py)。"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.graph_coloring.data_loaders.random import greedy_colors
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput

SPEC = get_problem("graph_coloring")
CONSTRAINTS = ("adjacent_differ", "color_limit")
# 三角形 0-1-2 と、2 につながる頂点 3(3 色で塗れる)
SMALL = ColoringInput(num_vertices=4, edges=[(0, 1), (0, 2), (1, 2), (2, 3)], max_colors=3)


def test_random_loader_is_reproducible_and_max_colors_is_a_valid_bound() -> None:
    loader = SPEC.loaders["random"]
    data = loader.load({"num_vertices": 20, "density": 0.3}, 2)
    assert data == loader.load({"num_vertices": 20, "density": 0.3}, 2)
    assert 1 <= data.max_colors <= 20
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({"num_vertices": 20, "typo": 1}, 2)


def test_greedy_colors_of_a_triangle_is_three() -> None:
    assert greedy_colors(3, [(0, 1), (0, 2), (1, 2)]) == 3
    assert greedy_colors(3, []) == 1


def test_validator_reports_violations_and_terms() -> None:
    # 辺 (0, 1) が同じ色、頂点 3 の色 2 が色の数 2 以上
    bad = ColoringOutput(color_of_vertex=[0, 0, 1, 2], num_colors=2)
    result = SPEC.validator.validate(SMALL, bad, CONSTRAINTS, {"num_colors": 2.0})
    messages = [v.message for v in result.violations]
    assert messages == ["辺 (0, 1) の両端が同じ色 0", "頂点 3 の色 2 が 0〜1 の外"]
    assert result.objective_terms == {"num_colors": 2.0}
    good = ColoringOutput(color_of_vertex=[0, 1, 2, 0], num_colors=3)
    assert SPEC.validator.validate(SMALL, good, CONSTRAINTS, {"num_colors": 3.0}).ok
