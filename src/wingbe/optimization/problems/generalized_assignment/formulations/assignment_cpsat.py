"""一般化割当問題の割り当て型の定式化(CP-SAT)。変数と制約は assignment_pulp.py と同じ。

データは整数なので、同じ問題をそのまま解ける。数式は docs/problems/generalized_assignment.md の
「定式化」。関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer, integer_data
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.generalized_assignment.dtos import GapInput, GapOutput


class AssignmentCpsat(CpsatOptimizer[GapInput, GapOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 担当の添字 i = 0..num_agents-1、仕事の添字 j = 0..num_jobs-1
        self.agents = range(d.num_agents)
        self.jobs = range(d.num_jobs)
        # 整数にしたデータ(費用 c_ij・資源 a_ij・容量 b_i)
        self.costs = [[integer_data(c, "費用") for c in row] for row in d.costs]
        self.resources = [[integer_data(a, "資源") for a in row] for row in d.resources]
        self.capacities = [integer_data(b, "容量") for b in d.capacities]
        # x[i, j] ∈ {0, 1}:担当 i が仕事 j をするなら 1
        self.x: dict[tuple[int, int], cp_model.IntVar] = {
            (i, j): m.new_bool_var(f"x_{i}_{j}") for i in self.agents for j in self.jobs
        }

    # ===== 制約 =====

    def _add_job_is_assigned_constraint(self) -> None:
        """どの仕事も、担当のちょうど 1 人に割り当てる:Σ_i x[i,j] = 1。"""
        for j in self.jobs:
            self.model.add(sum(self.x[i, j] for i in self.agents) == 1)

    def _add_capacity_constraint(self) -> None:
        """担当が使う資源の合計は容量以下:Σ_j a_ij x[i,j] <= b_i。"""
        for i in self.agents:
            used = sum(self.resources[i][j] * self.x[i, j] for j in self.jobs)
            self.model.add(used <= self.capacities[i])

    # ===== 目的項 =====

    def _add_assignment_cost_objective(self) -> Expr:
        """割り当ての費用の合計 Σ_ij c_ij x[i,j]。"""
        return sum(self.costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> GapOutput:
        def agent_of(j: int) -> int:
            return next((i for i in self.agents if self.solver.boolean_value(self.x[i, j])), -1)

        return GapOutput(agent_of_job=[agent_of(j) for j in self.jobs])
