"""グラフ彩色問題の割り当て型の定式化(PuLP)。x[v,c] = 頂点 v に色 c、w[c] = 色 c を使う(0-1)。

数式は docs/problems/graph_coloring.md の「定式化」。関連:modelers/pulp_optimizer.py、
同じ定式化の他のモデラー版(assignment_*.py)。
"""

from __future__ import annotations

import pulp

from wingbe.optimization.common.modelers.pulp_optimizer import PulpOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput


class AssignmentPulp(PulpOptimizer[ColoringInput, ColoringOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.prob.add_variable
        # 頂点の添字 v = 0..num_vertices-1、色の添字 c = 0..max_colors-1
        self.vertices = range(d.num_vertices)
        self.colors = range(d.max_colors)
        # x[v, c] ∈ {0, 1}:頂点 v を色 c で塗るなら 1
        self.x = {
            (v, c): add(f"x_{v}_{c}", cat="Binary") for v in self.vertices for c in self.colors
        }
        # w[c] ∈ {0, 1}:色 c を使うなら 1
        self.w = [add(f"w_{c}", cat="Binary") for c in self.colors]

    def _add_model_structure(self) -> None:
        """どの頂点もちょうど 1 色:Σ_c x[v,c] = 1。対称性の除去:w[c] >= w[c+1]、x[0,0] = 1。"""
        for v in self.vertices:
            self.prob += (pulp.lpSum(self.x[v, c] for c in self.colors) == 1, f"one_color_{v}")
        for c in self.colors[:-1]:
            self.prob += (self.w[c] >= self.w[c + 1], f"order_{c}")
        self.prob += (self.x[0, 0] == 1, "first_vertex")

    # ===== 制約 =====

    def _add_adjacent_differ_constraint(self) -> None:
        """辺の両端は違う色:x[u,c] + x[v,c] <= 1(辺 (u, v)、色 c ごと)。"""
        for u, v in self.data.edges:
            for c in self.colors:
                self.prob += (self.x[u, c] + self.x[v, c] <= 1, f"differ_{u}_{v}_{c}")

    def _add_color_limit_constraint(self) -> None:
        """使う色だけで塗る:x[v,c] <= w[c](w の順序と合わせて、色は色の数 Σ_c w[c] 未満)。"""
        for (v, c), x in self.x.items():
            self.prob += (x <= self.w[c], f"limit_{v}_{c}")

    # ===== 目的項 =====

    def _add_num_colors_objective(self) -> Expr:
        """使う色の数 Σ_c w[c]。"""
        return pulp.lpSum(self.w)

    # ===== 解の取り出し =====

    def _extract_output(self) -> ColoringOutput:
        def color_of(v: int) -> int:
            return next((c for c in self.colors if (self.x[v, c].value() or 0) > 0.5), -1)

        return ColoringOutput(
            color_of_vertex=[color_of(v) for v in self.vertices],
            num_colors=round(sum(w.value() or 0 for w in self.w)),
        )
