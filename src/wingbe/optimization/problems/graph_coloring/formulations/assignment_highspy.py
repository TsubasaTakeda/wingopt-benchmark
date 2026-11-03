"""グラフ彩色問題の割り当て型の定式化(HiGHS)。変数と制約は assignment_pulp.py と同じ。

数式は docs/problems/graph_coloring.md の「定式化」。関連:modelers/highspy_optimizer.py。
"""

from __future__ import annotations

import highspy

from wingbe.optimization.common.modelers.highspy_optimizer import HighspyOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput

_INTEGER = highspy.HighsVarType.kInteger


class AssignmentHighspy(HighspyOptimizer[ColoringInput, ColoringOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.model.addVariable
        # 頂点の添字 v = 0..num_vertices-1、色の添字 c = 0..max_colors-1
        self.vertices = range(d.num_vertices)
        self.colors = range(d.max_colors)
        # x[v, c] ∈ {0, 1}:頂点 v を色 c で塗るなら 1
        self.x = {
            (v, c): add(lb=0, ub=1, type=_INTEGER, name=f"x_{v}_{c}")
            for v in self.vertices
            for c in self.colors
        }
        # w[c] ∈ {0, 1}:色 c を使うなら 1
        self.w = [add(lb=0, ub=1, type=_INTEGER, name=f"w_{c}") for c in self.colors]

    def _add_model_structure(self) -> None:
        """どの頂点もちょうど 1 色:Σ_c x[v,c] = 1。対称性の除去:w[c] >= w[c+1]、x[0,0] = 1。"""
        m = self.model
        for v in self.vertices:
            m.addConstr(m.qsum(self.x[v, c] for c in self.colors) == 1)
        for c in self.colors[:-1]:
            m.addConstr(self.w[c] - self.w[c + 1] >= 0)
        m.addConstr(self.x[0, 0] == 1)

    # ===== 制約 =====

    def _add_adjacent_differ_constraint(self) -> None:
        """辺の両端は違う色:x[u,c] + x[v,c] <= 1(辺 (u, v)、色 c ごと)。"""
        for u, v in self.data.edges:
            for c in self.colors:
                self.model.addConstr(self.x[u, c] + self.x[v, c] <= 1)

    def _add_color_limit_constraint(self) -> None:
        """使う色だけで塗る:x[v,c] <= w[c](w の順序と合わせて、色は色の数 Σ_c w[c] 未満)。"""
        for (_, c), x in self.x.items():
            self.model.addConstr(x - self.w[c] <= 0)

    # ===== 目的項 =====

    def _add_num_colors_objective(self) -> Expr:
        """使う色の数 Σ_c w[c]。"""
        return self.model.qsum(self.w)

    # ===== 解の取り出し =====

    def _extract_output(self) -> ColoringOutput:
        val = self.model.val

        def color_of(v: int) -> int:
            return next((c for c in self.colors if val(self.x[v, c]) > 0.5), -1)

        return ColoringOutput(
            color_of_vertex=[color_of(v) for v in self.vertices],
            num_colors=round(sum(val(w) for w in self.w)),
        )
