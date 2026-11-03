"""グラフ彩色問題の色型の定式化(CP-SAT)。c[v] = 頂点 v の色、k = 色の数(整数)。

頂点ごとの 1 色は変数の意味で表すので制約が要らない。辺の両端の違いは ≠ で書く。
数式は docs/problems/graph_coloring.md の「定式化」。関連:modelers/cpsat_optimizer.py、
同じ定式化の wingopt 版(color_wingopt.py)。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput


class ColorCpsat(CpsatOptimizer[ColoringInput, ColoringOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, new = self.data, self.model.new_int_var
        # 頂点の添字 v = 0..num_vertices-1
        self.vertices = range(d.num_vertices)
        # c[v] ∈ {0, …, max_colors−1}:頂点 v の色(整数)
        self.c: list[cp_model.IntVar] = [new(0, d.max_colors - 1, f"c_{v}") for v in self.vertices]
        # k ∈ {1, …, max_colors}:使う色の数(整数)
        self.k = new(1, d.max_colors, "k")

    def _add_model_structure(self) -> None:
        """対称性の除去:頂点 0 は色 0(c[0] = 0)。"""
        self.model.add(self.c[0] == 0)

    # ===== 制約 =====

    def _add_adjacent_differ_constraint(self) -> None:
        """辺の両端は違う色:c[u] ≠ c[v](辺 (u, v) ごと)。"""
        for u, v in self.data.edges:
            self.model.add(self.c[u] != self.c[v])

    def _add_color_limit_constraint(self) -> None:
        """色は色の数未満:c[v] + 1 <= k。"""
        for c in self.c:
            self.model.add(c + 1 <= self.k)

    # ===== 目的項 =====

    def _add_num_colors_objective(self) -> Expr:
        """使う色の数 k。"""
        return 1 * self.k

    # ===== 解の取り出し =====

    def _extract_output(self) -> ColoringOutput:
        return ColoringOutput(
            color_of_vertex=[int(self.solver.value(c)) for c in self.c],
            num_colors=int(self.solver.value(self.k)),
        )
