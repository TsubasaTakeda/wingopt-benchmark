"""一般化割当問題の割り当て型の定式化(GLPK)。変数と制約は assignment_pulp.py と同じ。

GLPK にはモデラーが無いため、linear_builder.py の LinearModel に書く(等式は equal_to)。数式は
docs/problems/generalized_assignment.md の「定式化」。関連:modelers/glpk_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.glpk_optimizer import GlpkOptimizer
from wingbe.optimization.common.modelers.linear_builder import LinExpr, lin_sum
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.generalized_assignment.dtos import GapInput, GapOutput


class AssignmentGlpk(GlpkOptimizer[GapInput, GapOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 担当の添字 i = 0..num_agents-1、仕事の添字 j = 0..num_jobs-1
        self.agents = range(d.num_agents)
        self.jobs = range(d.num_jobs)
        # x[i, j] ∈ {0, 1}:担当 i が仕事 j をするなら 1
        self.x: dict[tuple[int, int], LinExpr] = {
            (i, j): m.add_binary(f"x_{i}_{j}") for i in self.agents for j in self.jobs
        }

    # ===== 制約 =====

    def _add_job_is_assigned_constraint(self) -> None:
        """どの仕事も、担当のちょうど 1 人に割り当てる:Σ_i x[i,j] = 1。"""
        for j in self.jobs:
            assigned = lin_sum(self.x[i, j] for i in self.agents)
            self.model.add_constraint(assigned.equal_to(1), f"assign_{j}")

    def _add_capacity_constraint(self) -> None:
        """担当が使う資源の合計は容量以下:Σ_j a_ij x[i,j] <= b_i。"""
        a = self.data.resources
        for i in self.agents:
            used = lin_sum(a[i][j] * self.x[i, j] for j in self.jobs)
            self.model.add_constraint(used <= self.data.capacities[i], f"capacity_{i}")

    # ===== 目的項 =====

    def _add_assignment_cost_objective(self) -> Expr:
        """割り当ての費用の合計 Σ_ij c_ij x[i,j]。"""
        c = self.data.costs
        return lin_sum(c[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> GapOutput:
        def agent_of(j: int) -> int:
            return next((i for i in self.agents if self.x[i, j].value(self.values) > 0.5), -1)

        return GapOutput(agent_of_job=[agent_of(j) for j in self.jobs])
