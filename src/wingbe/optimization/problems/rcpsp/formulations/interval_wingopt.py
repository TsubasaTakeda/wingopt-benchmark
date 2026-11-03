"""RCPSP の区間型の定式化(wingopt)。変数と制約は interval_cpsat.py と同じ。

区間と cumulative は wingopt.cp・wingopt.ls だけが扱える(wingopt.mip・wingopt.lp では UNSUPPORTED。
それも結果として残す)。数式は docs/problems/rcpsp.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput


class IntervalWingopt(WingoptOptimizer[RcpspInput, RcpspOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.model.add_vars
        # 作業の数 n(添字 j)
        self.n = d.num_tasks
        p = d.durations
        # s[j] ∈ {0, …, H − p_j}:作業 j の開始時刻(整数。形 (n,))
        upper = [d.horizon - p[j] for j in range(self.n)]
        self.s = add("s", (self.n,), kind="integer", lb=0, ub=upper)
        # 作業 j の区間 [s_j, s_j + p_j)
        self.interval = [
            self.model.add_interval(self.s[j], p[j], group="interval") for j in range(self.n)
        ]
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数。形 (1,))
        self.c = add("makespan", (1,), kind="integer", lb=0, ub=d.horizon)

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """先行関係:s_i − s_j <= −p_i(作業 i が終わってから j を始める)。"""
        p = self.data.durations
        for i, j in self.data.precedences:
            self.model.add_constraint(self.s[i] - self.s[j] <= -p[i], group="precedence")

    def _add_resource_constraint(self) -> None:
        """資源の容量:資源 k ごとに cumulative(使う作業の区間、使用量 r_jk、容量 R_k)。"""
        d = self.data
        for k, capacity in enumerate(d.capacities):
            users = [j for j in range(self.n) if d.demands[j][k] > 0]
            if users:
                intervals = [self.interval[j] for j in users]
                demands = [d.demands[j][k] for j in users]
                self.model.add_cumulative(intervals, demands, capacity, group="resource")

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:s_j − C <= −p_j。"""
        for j in range(self.n):
            ends = self.s[j] - self.c[0] <= -self.data.durations[j]
            self.model.add_constraint(ends, group="completion")

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return self.c[0]

    # ===== 解の取り出し =====

    def _extract_output(self) -> RcpspOutput:
        return RcpspOutput(
            starts=[round(v) for v in self.evaluate_array(self.s)],
            makespan=round(self.evaluate_array(self.c)[0]),
        )
