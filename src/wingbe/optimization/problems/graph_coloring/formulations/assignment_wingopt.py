"""グラフ彩色問題の割り当て型の定式化(wingopt)。変数と制約は assignment_pulp.py と同じ。

頂点ごとの 1 色は行列の等式 x 1 = 1、色の使用は x <= 1 w(w を頂点の数だけ並べた行列)を 1 本で足す。
線形制約だけなので wingopt.mip・wingopt.cp・wingopt.ls のどれでも解ける(wingopt.lp は UNSUPPORTED)。
色を整数変数で持つ形は color_wingopt.py。数式は docs/problems/graph_coloring.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput


class AssignmentWingopt(WingoptOptimizer[ColoringInput, ColoringOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 頂点の数 nv(添字 v)、色の数 nc(添字 c)
        self.nv, self.nc = self.data.num_vertices, self.data.max_colors
        # x[v, c] ∈ {0, 1}:頂点 v を色 c で塗るなら 1(形 (nv, nc))
        self.x = self.model.add_vars("x", (self.nv, self.nc), kind="binary", ub=1)
        # w[0, c] ∈ {0, 1}:色 c を使うなら 1(形 (1, nc) の行ベクトル)
        self.w = self.model.add_vars("w", (1, self.nc), kind="binary", ub=1)

    def _add_model_structure(self) -> None:
        """どの頂点もちょうど 1 色:x 1 = 1。対称性の除去:w[c] >= w[c+1]、x[0,0] = 1。"""
        self.model.add_constraint(self.x @ ([[1.0]] * self.nc) == 1, group="one_color")
        if self.nc > 1:
            order = self.w[:, : self.nc - 1] - self.w[:, 1:]
            self.model.add_constraint(order >= 0, group="symmetry")
        self.model.add_constraint(self.x[0, 0] == 1, group="symmetry")

    # ===== 制約 =====

    def _add_adjacent_differ_constraint(self) -> None:
        """辺の両端は違う色:x[u,:] + x[v,:] <= 1(辺 (u, v) ごとに、色の数の本数)。"""
        for u, v in self.data.edges:
            self.model.add_constraint(self.x[u, :] + self.x[v, :] <= 1, group="adjacent_differ")

    def _add_color_limit_constraint(self) -> None:
        """使う色だけで塗る:x <= 1 w(w の順序と合わせて、色は色の数 Σ_c w[c] 未満)。"""
        spread = [[1.0]] * self.nv @ self.w
        self.model.add_constraint(self.x - spread <= 0, group="color_limit")

    # ===== 目的項 =====

    def _add_num_colors_objective(self) -> Expr:
        """使う色の数 Σ_c w[c]。"""
        return self.w.sum()

    # ===== 解の取り出し =====

    def _extract_output(self) -> ColoringOutput:
        # 値は行優先:[v, c] は v * nc + c 番目
        values, nc = self.evaluate_array(self.x), self.nc
        colors = [
            next((c for c in range(nc) if values[v * nc + c] > 0.5), -1) for v in range(self.nv)
        ]
        return ColoringOutput(
            color_of_vertex=colors, num_colors=round(sum(self.evaluate_array(self.w)))
        )
