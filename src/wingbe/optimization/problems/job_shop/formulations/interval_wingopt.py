"""ジョブショップの区間型の定式化(wingopt)。変数と制約は interval_cpsat.py と同じ。

区間と no_overlap は wingopt.cp・wingopt.ls だけが扱える(wingopt.mip・wingopt.lp では UNSUPPORTED。
それも結果として残す)。数式は docs/problems/job_shop.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.job_shop.dtos import JobShopInput, JobShopOutput


class IntervalWingopt(WingoptOptimizer[JobShopInput, JobShopOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.model.add_vars
        # 作業 (j, k) の添字、時刻の上限 H
        self.ops, self.horizon = d.operations, d.horizon
        # 1 本の列に並べた作業の位置(作業 (j, k) は s の index[j, k] 番目)
        self.index = {op: i for i, op in enumerate(self.ops)}
        p = d.durations
        upper = [self.horizon - p[j][k] for j, k in self.ops]
        # s[i] ∈ {0, …, H − p_i}:i 番目の作業の開始時刻(整数。形 (作業の数,))
        self.s = add("s", (len(self.ops),), kind="integer", lb=0, ub=upper)
        # 作業 (j, k) の区間 [s, s + p_jk)
        self.interval = {
            (j, k): self.model.add_interval(self.s[i], p[j][k], group="interval")
            for (j, k), i in self.index.items()
        }
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数。形 (1,))
        self.c = add("makespan", (1,), kind="integer", lb=0, ub=self.horizon)

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """仕事の中の順序:s[j,k] − s[j,k+1] <= −p_jk。"""
        p, at = self.data.durations, self.index
        for j, k in self.ops:
            if k + 1 < len(p[j]):
                follow = self.s[at[j, k]] - self.s[at[j, k + 1]] <= -p[j][k]
                self.model.add_constraint(follow, group="precedence")

    def _add_no_overlap_constraint(self) -> None:
        """同じ機械の作業は重ならない:機械ごとに no_overlap(その機械の作業の区間)。"""
        for machine in range(self.data.num_machines):
            ops = self.data.operations_on(machine)
            self.model.add_no_overlap([self.interval[op] for op in ops], group="no_overlap")

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:s[j,k] − C <= −p_jk。"""
        p = self.data.durations
        for (j, k), i in self.index.items():
            self.model.add_constraint(self.s[i] - self.c[0] <= -p[j][k], group="completion")

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return self.c[0]

    # ===== 解の取り出し =====

    def _extract_output(self) -> JobShopOutput:
        values = self.evaluate_array(self.s)
        starts = [[round(values[self.index[j, k]]) for k in range(len(row))]
                  for j, row in enumerate(self.data.durations)]  # fmt: skip
        return JobShopOutput(starts=starts, makespan=round(self.evaluate_array(self.c)[0]))
