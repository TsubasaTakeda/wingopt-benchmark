"""グラフ彩色問題の色型の定式化(wingopt)。変数と制約は color_cpsat.py と同じ。

辺の両端の違い c[u] ≠ c[v] は、2 つの式の all_different で書く。all_different は wingopt.cp・
wingopt.ls だけが扱える(wingopt.mip・wingopt.lp では UNSUPPORTED。それも結果として残す)。
数式は docs/problems/graph_coloring.md の「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput


class ColorWingopt(WingoptOptimizer[ColoringInput, ColoringOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.model.add_vars
        # 頂点の数 nv(添字 v)
        self.nv = d.num_vertices
        # c[v] ∈ {0, …, max_colors−1}:頂点 v の色(整数。形 (nv,))
        self.c = add("c", (self.nv,), kind="integer", lb=0, ub=d.max_colors - 1)
        # k ∈ {1, …, max_colors}:使う色の数(整数。形 (1,))
        self.k = add("k", (1,), kind="integer", lb=1, ub=d.max_colors)

    def _add_model_structure(self) -> None:
        """対称性の除去:頂点 0 は色 0(c[0] = 0)。"""
        self.model.add_constraint(self.c[0] == 0, group="symmetry")

    # ===== 制約 =====

    def _add_adjacent_differ_constraint(self) -> None:
        """辺の両端は違う色:c[u] ≠ c[v](辺 (u, v) ごとに、2 つの式の all_different)。"""
        for u, v in self.data.edges:
            self.model.add_all_different([self.c[u], self.c[v]], group="adjacent_differ")

    def _add_color_limit_constraint(self) -> None:
        """色は色の数未満:c[v] − k <= −1。"""
        for v in range(self.nv):
            self.model.add_constraint(self.c[v] - self.k[0] <= -1, group="color_limit")

    # ===== 目的項 =====

    def _add_num_colors_objective(self) -> Expr:
        """使う色の数 k。"""
        return self.k[0]

    # ===== 解の取り出し =====

    def _extract_output(self) -> ColoringOutput:
        return ColoringOutput(
            color_of_vertex=[round(v) for v in self.evaluate_array(self.c)],
            num_colors=round(self.evaluate_array(self.k)[0]),
        )
