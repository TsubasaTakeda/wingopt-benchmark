"""グラフ彩色問題の検証。制約(隣は違う色・色は色の数未満)を確かめ、目的項(色の数)を出力から読む。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput

Data = ColoringInput
Out = ColoringOutput


class ColoringValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_adjacent_differ_constraint(self, data: Data, output: Out) -> list[str]:
        """どの辺も、両端の頂点の色が違う。"""
        if len(output.color_of_vertex) != data.num_vertices:
            return [
                f"出力の頂点の数 {len(output.color_of_vertex)} が入力 {data.num_vertices} と違う"
            ]
        colors = output.color_of_vertex
        return [
            f"辺 ({u}, {v}) の両端が同じ色 {colors[u]}"
            for u, v in data.edges
            if colors[u] == colors[v]
        ]

    def _check_color_limit_constraint(self, data: Data, output: Out) -> list[str]:
        """どの頂点の色も 0〜色の数−1、色の数は使ってよい色の数以下。"""
        problems = [
            f"頂点 {v} の色 {c} が 0〜{output.num_colors - 1} の外"
            for v, c in enumerate(output.color_of_vertex)
            if not 0 <= c < output.num_colors
        ]
        if output.num_colors > data.max_colors:
            problems.append(f"色の数 {output.num_colors} が上限 {data.max_colors} を超える")
        return problems

    # ===== 目的項 =====

    def _compute_num_colors_objective(self, data: Data, output: Out) -> float:
        """使う色の数(出力の num_colors。どの頂点の色もこれ未満なのは color_limit で確かめる)。"""
        return float(output.num_colors)
