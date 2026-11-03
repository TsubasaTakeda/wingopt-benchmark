"""RCPSP の区間型の定式化(CP-SAT)。s = 作業の開始時刻(整数)の区間、資源ごとに cumulative。

時刻ごとの 0-1 変数は要らない。数式は docs/problems/rcpsp.md の「定式化」。
関連:modelers/cpsat_optimizer.py、同じ定式化の wingopt 版(interval_wingopt.py)。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput


class IntervalCpsat(CpsatOptimizer[RcpspInput, RcpspOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 作業の添字 j = 0..num_tasks-1
        self.tasks = range(d.num_tasks)
        p = d.durations
        # s[j] ∈ {0, …, H − p_j}:作業 j の開始時刻(整数)
        self.s: list[cp_model.IntVar] = [
            m.new_int_var(0, d.horizon - p[j], f"s_{j}") for j in self.tasks
        ]
        # 作業 j の区間 [s_j, s_j + p_j)
        self.interval = [
            m.new_fixed_size_interval_var(self.s[j], p[j], f"task_{j}") for j in self.tasks
        ]
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数)
        self.c = m.new_int_var(0, d.horizon, "makespan")

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """先行関係:s_i + p_i <= s_j(作業 i が終わってから j を始める)。"""
        p = self.data.durations
        for i, j in self.data.precedences:
            self.model.add(self.s[i] + p[i] <= self.s[j])

    def _add_resource_constraint(self) -> None:
        """資源の容量:資源 k ごとに cumulative(使う作業の区間、使用量 r_jk、容量 R_k)。"""
        d = self.data
        for k, capacity in enumerate(d.capacities):
            users = [j for j in self.tasks if d.demands[j][k] > 0]
            if users:
                intervals = [self.interval[j] for j in users]
                self.model.add_cumulative(intervals, [d.demands[j][k] for j in users], capacity)

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:s_j + p_j <= C。"""
        for j in self.tasks:
            self.model.add(self.s[j] + self.data.durations[j] <= self.c)

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return 1 * self.c

    # ===== 解の取り出し =====

    def _extract_output(self) -> RcpspOutput:
        val = self.solver.value
        return RcpspOutput(starts=[int(val(s)) for s in self.s], makespan=int(val(self.c)))
