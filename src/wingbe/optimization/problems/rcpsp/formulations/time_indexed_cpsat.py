"""RCPSP の時刻添字型の定式化(CP-SAT)。変数と制約は time_indexed_pulp.py と同じ。

区間と cumulative を使う形は interval_cpsat.py。数式は docs/problems/rcpsp.md の「定式化」。
関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput


class TimeIndexedCpsat(CpsatOptimizer[RcpspInput, RcpspOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 作業の添字 j = 0..num_tasks-1、時刻の添字 t = 0..H−1
        self.tasks, self.times = range(d.num_tasks), range(d.horizon)
        # x[j, t] ∈ {0, 1}:作業 j を時刻 t に始めるなら 1(t = 0〜H − p_j)
        self.x: dict[tuple[int, int], cp_model.IntVar] = {
            (j, t): m.new_bool_var(f"x_{j}_{t}") for j in self.tasks for t in d.start_times(j)
        }
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数)
        self.c = m.new_int_var(0, d.horizon, "makespan")
        # S_j = Σ_t t x[j,t]:作業 j の開始時刻(式)
        self.start = [sum(t * self.x[j, t] for t in d.start_times(j)) for j in self.tasks]

    def _add_model_structure(self) -> None:
        """どの作業もちょうど 1 回始める:Σ_t x[j,t] = 1。"""
        for j in self.tasks:
            self.model.add(sum(self.x[j, t] for t in self.data.start_times(j)) == 1)

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """先行関係:S_i + p_i <= S_j(作業 i が終わってから j を始める)。"""
        p = self.data.durations
        for i, j in self.data.precedences:
            self.model.add(self.start[i] + p[i] <= self.start[j])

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
                    self.model.add(sum(used) <= capacity)

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:S_j + p_j <= C。"""
        for j in self.tasks:
            self.model.add(self.start[j] + self.data.durations[j] <= self.c)

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return 1 * self.c

    # ===== 解の取り出し =====

    def _extract_output(self) -> RcpspOutput:
        def start_of(j: int) -> int:
            times = self.data.start_times(j)
            return next((t for t in times if self.solver.boolean_value(self.x[j, t])), -1)

        return RcpspOutput(
            starts=[start_of(j) for j in self.tasks], makespan=int(self.solver.value(self.c))
        )
