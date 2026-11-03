"""RCPSP の時刻添字型の定式化(HiGHS)。変数と制約は time_indexed_pulp.py と同じ。

数式は docs/problems/rcpsp.md の「定式化」。関連:modelers/highspy_optimizer.py。
"""

from __future__ import annotations

import highspy

from wingbe.optimization.common.modelers.highspy_optimizer import HighspyOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput

_INTEGER = highspy.HighsVarType.kInteger


class TimeIndexedHighspy(HighspyOptimizer[RcpspInput, RcpspOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add, qsum = self.data, self.model.addVariable, self.model.qsum
        # 作業の添字 j = 0..num_tasks-1、時刻の添字 t = 0..H−1
        self.tasks, self.times = range(d.num_tasks), range(d.horizon)
        # x[j, t] ∈ {0, 1}:作業 j を時刻 t に始めるなら 1(t = 0〜H − p_j)
        self.x = {
            (j, t): add(lb=0, ub=1, type=_INTEGER, name=f"x_{j}_{t}")
            for j in self.tasks
            for t in d.start_times(j)
        }
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数)
        self.c = add(lb=0, ub=d.horizon, type=_INTEGER, name="makespan")
        # S_j = Σ_t t x[j,t]:作業 j の開始時刻(式)
        self.start = [qsum(t * self.x[j, t] for t in d.start_times(j)) for j in self.tasks]

    def _add_model_structure(self) -> None:
        """どの作業もちょうど 1 回始める:Σ_t x[j,t] = 1。"""
        for j in self.tasks:
            starts = self.model.qsum(self.x[j, t] for t in self.data.start_times(j))
            self.model.addConstr(starts == 1)

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """先行関係:S_i + p_i <= S_j(作業 i が終わってから j を始める)。"""
        p = self.data.durations
        for i, j in self.data.precedences:
            self.model.addConstr(self.start[i] - self.start[j] <= -p[i])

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
                    self.model.addConstr(self.model.qsum(used) <= capacity)

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:S_j + p_j <= C。"""
        for j in self.tasks:
            self.model.addConstr(self.start[j] - self.c <= -self.data.durations[j])

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return self.model.qsum([self.c])

    # ===== 解の取り出し =====

    def _extract_output(self) -> RcpspOutput:
        val = self.model.val

        def start_of(j: int) -> int:
            return next((t for t in self.data.start_times(j) if val(self.x[j, t]) > 0.5), -1)

        return RcpspOutput(starts=[start_of(j) for j in self.tasks], makespan=round(val(self.c)))
