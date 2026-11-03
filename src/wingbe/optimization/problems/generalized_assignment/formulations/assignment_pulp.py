"""一般化割当問題の割り当て型の定式化(PuLP)。x[i,j] = 担当 i が仕事 j をする(0-1)。

数式は docs/problems/generalized_assignment.md の「定式化」。関連:modelers/pulp_optimizer.py、
同じ定式化の他のモデラー版(assignment_*.py)。
"""

from __future__ import annotations

import pulp

from wingbe.optimization.common.modelers.pulp_optimizer import PulpOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.generalized_assignment.dtos import GapInput, GapOutput


class AssignmentPulp(PulpOptimizer[GapInput, GapOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 担当の添字 i = 0..num_agents-1、仕事の添字 j = 0..num_jobs-1
        self.agents = range(d.num_agents)
        self.jobs = range(d.num_jobs)
        # x[i, j] ∈ {0, 1}:担当 i が仕事 j をするなら 1
        self.x: dict[tuple[int, int], pulp.LpVariable] = {
            (i, j): self.prob.add_variable(f"x_{i}_{j}", cat="Binary")
            for i in self.agents
            for j in self.jobs
        }

    # ===== 制約 =====

    def _add_job_is_assigned_constraint(self) -> None:
        """どの仕事も、担当のちょうど 1 人に割り当てる:Σ_i x[i,j] = 1。"""
        for j in self.jobs:
            self.prob += (pulp.lpSum(self.x[i, j] for i in self.agents) == 1, f"assign_{j}")

    def _add_capacity_constraint(self) -> None:
        """担当が使う資源の合計は容量以下:Σ_j a_ij x[i,j] <= b_i。"""
        a = self.data.resources
        for i in self.agents:
            used = pulp.lpSum(a[i][j] * self.x[i, j] for j in self.jobs)
            self.prob += (used <= self.data.capacities[i], f"capacity_{i}")

    # ===== 目的項 =====

    def _add_assignment_cost_objective(self) -> Expr:
        """割り当ての費用の合計 Σ_ij c_ij x[i,j]。"""
        c = self.data.costs
        return pulp.lpSum(c[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> GapOutput:
        def agent_of(j: int) -> int:
            return next((i for i in self.agents if (self.x[i, j].value() or 0) > 0.5), -1)

        return GapOutput(agent_of_job=[agent_of(j) for j in self.jobs])
