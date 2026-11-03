"""一般化割当問題の割り当て型の定式化(wingopt)。変数と制約は assignment_pulp.py と同じ。

式は配列の演算子(@・要素ごとの積)で数式とほぼ同じ形に書く。0-1 変数を使うので wingopt.lp では
UNSUPPORTED になる(それも結果として残す)。数式は docs/problems/generalized_assignment.md の
「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.generalized_assignment.dtos import GapInput, GapOutput


class AssignmentWingopt(WingoptOptimizer[GapInput, GapOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 担当の数 na(添字 i)、仕事の数 nj(添字 j)
        self.na, self.nj = self.data.num_agents, self.data.num_jobs
        # x[i, j] ∈ {0, 1}:担当 i が仕事 j をするなら 1(形 (na, nj))
        self.x = self.model.add_vars("x", (self.na, self.nj), kind="binary", ub=1)

    # ===== 制約 =====

    def _add_job_is_assigned_constraint(self) -> None:
        """どの仕事も、担当のちょうど 1 人に割り当てる:1^T x = 1(列ごとの和。形 (1, nj))。"""
        ones = [[1.0] * self.na]
        self.model.add_constraint(ones @ self.x == 1, group="job_is_assigned")

    def _add_capacity_constraint(self) -> None:
        """担当が使う資源の合計は容量以下:(a ∘ x) 1 <= b(行ごとの和。形 (na, 1))。"""
        used = (self.x * self.data.resources) @ ([[1.0]] * self.nj)
        capacities = [[b] for b in self.data.capacities]
        self.model.add_constraint(used <= capacities, group="capacity")

    # ===== 目的項 =====

    def _add_assignment_cost_objective(self) -> Expr:
        """割り当ての費用の合計 Σ_ij c_ij x[i,j](要素ごとの積の総和)。"""
        return (self.x * self.data.costs).sum()

    # ===== 解の取り出し =====

    def _extract_output(self) -> GapOutput:
        # x の値(行優先:x[i, j] は i * nj + j 番目)
        x = self.evaluate_array(self.x)

        def agent_of(j: int) -> int:
            return next((i for i in range(self.na) if x[i * self.nj + j] > 0.5), -1)

        return GapOutput(agent_of_job=[agent_of(j) for j in range(self.nj)])
