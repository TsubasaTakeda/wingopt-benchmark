"""グラフ彩色問題の割り当て型の定式化(CP-SAT)。変数と制約は assignment_pulp.py と同じ。

色を整数変数で持つ形は color_cpsat.py。数式は docs/problems/graph_coloring.md の「定式化」。
関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput


class AssignmentCpsat(CpsatOptimizer[ColoringInput, ColoringOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, new = self.data, self.model.new_bool_var
        # 頂点の添字 v = 0..num_vertices-1、色の添字 c = 0..max_colors-1
        self.vertices = range(d.num_vertices)
        self.colors = range(d.max_colors)
        # x[v, c] ∈ {0, 1}:頂点 v を色 c で塗るなら 1
        self.x: dict[tuple[int, int], cp_model.IntVar] = {
            (v, c): new(f"x_{v}_{c}") for v in self.vertices for c in self.colors
        }
        # w[c] ∈ {0, 1}:色 c を使うなら 1
        self.w: list[cp_model.IntVar] = [new(f"w_{c}") for c in self.colors]

    def _add_model_structure(self) -> None:
        """どの頂点もちょうど 1 色:Σ_c x[v,c] = 1。対称性の除去:w[c] >= w[c+1]、x[0,0] = 1。"""
        for v in self.vertices:
            self.model.add(sum(self.x[v, c] for c in self.colors) == 1)
        for c in self.colors[:-1]:
            self.model.add(self.w[c] >= self.w[c + 1])
        self.model.add(self.x[0, 0] == 1)

    # ===== 制約 =====

    def _add_adjacent_differ_constraint(self) -> None:
        """辺の両端は違う色:x[u,c] + x[v,c] <= 1(辺 (u, v)、色 c ごと)。"""
        for u, v in self.data.edges:
            for c in self.colors:
                self.model.add(self.x[u, c] + self.x[v, c] <= 1)

    def _add_color_limit_constraint(self) -> None:
        """使う色だけで塗る:x[v,c] <= w[c](w の順序と合わせて、色は色の数 Σ_c w[c] 未満)。"""
        for (_, c), x in self.x.items():
            self.model.add(x <= self.w[c])

    # ===== 目的項 =====

    def _add_num_colors_objective(self) -> Expr:
        """使う色の数 Σ_c w[c]。"""
        return sum(self.w)

    # ===== 解の取り出し =====

    def _extract_output(self) -> ColoringOutput:
        def color_of(v: int) -> int:
            return next((c for c in self.colors if self.solver.boolean_value(self.x[v, c])), -1)

        return ColoringOutput(
            color_of_vertex=[color_of(v) for v in self.vertices],
            num_colors=sum(int(self.solver.value(w)) for w in self.w),
        )
