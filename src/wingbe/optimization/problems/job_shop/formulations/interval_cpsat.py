"""ジョブショップの区間型の定式化(CP-SAT)。s = 作業の開始時刻(整数)の区間、機械ごとに no_overlap。

順序の 0-1 変数と大きな M は要らない。数式は docs/problems/job_shop.md の「定式化」。
関連:modelers/cpsat_optimizer.py、同じ定式化の wingopt 版(interval_wingopt.py)。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.job_shop.dtos import JobShopInput, JobShopOutput


class IntervalCpsat(CpsatOptimizer[JobShopInput, JobShopOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 作業 (j, k) の添字、時刻の上限 H
        self.ops, self.horizon = d.operations, d.horizon
        p = d.durations
        # s[j, k] ∈ {0, …, H − p_jk}:作業 (j, k) の開始時刻(整数)
        self.s: dict[tuple[int, int], cp_model.IntVar] = {
            (j, k): m.new_int_var(0, self.horizon - p[j][k], f"s_{j}_{k}") for j, k in self.ops
        }
        # 作業 (j, k) の区間 [s, s + p_jk)
        self.interval = {
            (j, k): m.new_fixed_size_interval_var(self.s[j, k], p[j][k], f"op_{j}_{k}")
            for j, k in self.ops
        }
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数)
        self.c = m.new_int_var(0, self.horizon, "makespan")

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """仕事の中の順序:s[j,k] + p_jk <= s[j,k+1]。"""
        p = self.data.durations
        for j, k in self.ops:
            if k + 1 < len(p[j]):
                self.model.add(self.s[j, k] + p[j][k] <= self.s[j, k + 1])

    def _add_no_overlap_constraint(self) -> None:
        """同じ機械の作業は重ならない:機械ごとに no_overlap(その機械の作業の区間)。"""
        for machine in range(self.data.num_machines):
            ops = self.data.operations_on(machine)
            self.model.add_no_overlap([self.interval[op] for op in ops])

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:s[j,k] + p_jk <= C。"""
        p = self.data.durations
        for j, k in self.ops:
            self.model.add(self.s[j, k] + p[j][k] <= self.c)

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return 1 * self.c

    # ===== 解の取り出し =====

    def _extract_output(self) -> JobShopOutput:
        val = self.solver.value
        starts = [[int(val(self.s[j, k])) for k in range(len(row))]
                  for j, row in enumerate(self.data.durations)]  # fmt: skip
        return JobShopOutput(starts=starts, makespan=int(val(self.c)))
