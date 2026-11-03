"""RCPSP の時刻添字型の定式化(PuLP)。x[j,t] = 作業 j を時刻 t に始める(0-1)、C = makespan(整数)。

開始時刻は S_j = Σ_t t x[j,t] の式で表す。数式は docs/problems/rcpsp.md の「定式化」。
関連:modelers/pulp_optimizer.py、同じ定式化の他のモデラー版(time_indexed_*.py)。
"""

from __future__ import annotations

import pulp

from wingbe.optimization.common.modelers.pulp_optimizer import PulpOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput


class TimeIndexedPulp(PulpOptimizer[RcpspInput, RcpspOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.prob.add_variable
        # 作業の添字 j = 0..num_tasks-1、時刻の添字 t = 0..H−1
        self.tasks, self.times = range(d.num_tasks), range(d.horizon)
        # x[j, t] ∈ {0, 1}:作業 j を時刻 t に始めるなら 1(t = 0〜H − p_j)
        self.x = {
            (j, t): add(f"x_{j}_{t}", cat="Binary") for j in self.tasks for t in d.start_times(j)
        }
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数)
        self.c = add("makespan", 0, d.horizon, cat="Integer")
        # S_j = Σ_t t x[j,t]:作業 j の開始時刻(式)
        self.start = [pulp.lpSum(t * self.x[j, t] for t in d.start_times(j)) for j in self.tasks]

    def _add_model_structure(self) -> None:
        """どの作業もちょうど 1 回始める:Σ_t x[j,t] = 1。"""
        for j in self.tasks:
            starts = pulp.lpSum(self.x[j, t] for t in self.data.start_times(j))
            self.prob += (starts == 1, f"once_{j}")

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """先行関係:S_i + p_i <= S_j(作業 i が終わってから j を始める)。"""
        p = self.data.durations
        for i, j in self.data.precedences:
            self.prob += (self.start[i] + p[i] <= self.start[j], f"precedence_{i}_{j}")

    def _add_resource_constraint(self) -> None:
        """資源の容量:Σ_j r_jk Σ_{t−p_j<τ<=t} x[j,τ] <= R_k(時刻 t・資源 k ごと)。"""
        d = self.data
        for k, capacity in enumerate(d.capacities):
            users = [j for j in self.tasks if d.demands[j][k] > 0]
            for t in self.times:
                used = [
                    d.demands[j][k] * self.x[j, tau]
                    for j in users
                    for tau in d.running_starts(j, t)
                ]
                if used:
                    self.prob += (pulp.lpSum(used) <= capacity, f"resource_{k}_{t}")

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:S_j + p_j <= C。"""
        for j in self.tasks:
            self.prob += (self.start[j] + self.data.durations[j] <= self.c, f"completion_{j}")

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return pulp.lpSum([self.c])

    # ===== 解の取り出し =====

    def _extract_output(self) -> RcpspOutput:
        def start_of(j: int) -> int:
            times = self.data.start_times(j)
            return next((t for t in times if (self.x[j, t].value() or 0) > 0.5), -1)

        return RcpspOutput(
            starts=[start_of(j) for j in self.tasks], makespan=round(self.c.value() or 0)
        )
