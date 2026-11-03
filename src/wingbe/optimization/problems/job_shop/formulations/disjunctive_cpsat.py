"""ジョブショップの選言型の定式化(CP-SAT)。変数と制約は disjunctive_pulp.py と同じ。

区間と no_overlap を使う形は interval_cpsat.py。数式は docs/problems/job_shop.md の「定式化」。
関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.job_shop.dtos import JobShopInput, JobShopOutput


class DisjunctiveCpsat(CpsatOptimizer[JobShopInput, JobShopOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 作業 (j, k) の添字、同じ機械の作業の組 (a, b) の添字 e、時刻の上限 H(大きな M にも使う)
        self.ops, self.pairs, self.horizon = d.operations, d.machine_pairs(), d.horizon
        p = d.durations
        # s[j, k] ∈ {0, …, H − p_jk}:作業 (j, k) の開始時刻(整数)
        self.s: dict[tuple[int, int], cp_model.IntVar] = {
            (j, k): m.new_int_var(0, self.horizon - p[j][k], f"s_{j}_{k}") for j, k in self.ops
        }
        # y[e] ∈ {0, 1}:組 e = (a, b) で a を b より先に行うなら 1
        self.y = [m.new_bool_var(f"y_{e}") for e in range(len(self.pairs))]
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
        """同じ機械の 2 作業は重ならない:s_a + p_a <= s_b + H(1 − y)、s_b + p_b <= s_a + H y。"""
        p, big = self.data.durations, self.horizon
        for e, (a, b) in enumerate(self.pairs):
            sa, sb, y = self.s[a], self.s[b], self.y[e]
            self.model.add(sa + p[a[0]][a[1]] <= sb + big * (1 - y))
            self.model.add(sb + p[b[0]][b[1]] <= sa + big * y)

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
