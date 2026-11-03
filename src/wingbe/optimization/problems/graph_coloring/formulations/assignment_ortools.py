"""グラフ彩色問題の割り当て型の定式化(OR-Tools の pywraplp)。

変数と制約は assignment_pulp.py と同じ。GLOP・PDLP・CLP は LP 専用なので、0-1 変数を使う
このモデルは UNSUPPORTED になる(それも結果として残す)。
数式は docs/problems/graph_coloring.md の「定式化」。関連:modelers/ortools_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.ortools_optimizer import OrtoolsOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput


class AssignmentOrtools(OrtoolsOptimizer[ColoringInput, ColoringOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, new = self.data, self.model.BoolVar
        # 頂点の添字 v = 0..num_vertices-1、色の添字 c = 0..max_colors-1
        self.vertices = range(d.num_vertices)
        self.colors = range(d.max_colors)
        # x[v, c] ∈ {0, 1}:頂点 v を色 c で塗るなら 1
        self.x = {(v, c): new(f"x_{v}_{c}") for v in self.vertices for c in self.colors}
        # w[c] ∈ {0, 1}:色 c を使うなら 1
        self.w = [new(f"w_{c}") for c in self.colors]

    def _add_model_structure(self) -> None:
        """どの頂点もちょうど 1 色:Σ_c x[v,c] = 1。対称性の除去:w[c] >= w[c+1]、x[0,0] = 1。"""
        m = self.model
        for v in self.vertices:
            m.Add(m.Sum([self.x[v, c] for c in self.colors]) == 1, f"one_color_{v}")
        for c in self.colors[:-1]:
            m.Add(self.w[c] >= self.w[c + 1], f"order_{c}")
        m.Add(self.x[0, 0] == 1, "first_vertex")

    # ===== 制約 =====

    def _add_adjacent_differ_constraint(self) -> None:
        """辺の両端は違う色:x[u,c] + x[v,c] <= 1(辺 (u, v)、色 c ごと)。"""
        for u, v in self.data.edges:
            for c in self.colors:
                self.model.Add(self.x[u, c] + self.x[v, c] <= 1, f"differ_{u}_{v}_{c}")

    def _add_color_limit_constraint(self) -> None:
        """使う色だけで塗る:x[v,c] <= w[c](w の順序と合わせて、色は色の数 Σ_c w[c] 未満)。"""
        for (v, c), x in self.x.items():
            self.model.Add(x <= self.w[c], f"limit_{v}_{c}")

    # ===== 目的項 =====

    def _add_num_colors_objective(self) -> Expr:
        """使う色の数 Σ_c w[c]。"""
        return self.model.Sum(self.w)

    # ===== 解の取り出し =====

    def _extract_output(self) -> ColoringOutput:
        def color_of(v: int) -> int:
            return next((c for c in self.colors if self.x[v, c].solution_value() > 0.5), -1)

        return ColoringOutput(
            color_of_vertex=[color_of(v) for v in self.vertices],
            num_colors=round(sum(w.solution_value() for w in self.w)),
        )
