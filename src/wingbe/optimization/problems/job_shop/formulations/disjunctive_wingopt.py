"""ジョブショップの選言型の定式化(wingopt)。変数と制約は disjunctive_pulp.py と同じ。

線形制約と整数・0-1 変数だけなので、wingopt.mip・wingopt.cp・wingopt.ls のどれでも解ける
(wingopt.lp は UNSUPPORTED)。区間と no_overlap を使う形は interval_wingopt.py。
数式は docs/problems/job_shop.md の「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.job_shop.dtos import JobShopInput, JobShopOutput


class DisjunctiveWingopt(WingoptOptimizer[JobShopInput, JobShopOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.model.add_vars
        # 作業 (j, k) の添字、同じ機械の作業の組 (a, b) の添字 e、時刻の上限 H(大きな M にも使う)
        self.ops, self.pairs, self.horizon = d.operations, d.machine_pairs(), d.horizon
        # 1 本の列に並べた作業の位置(作業 (j, k) は s の index[j, k] 番目)
        self.index = {op: i for i, op in enumerate(self.ops)}
        upper = [self.horizon - d.durations[j][k] for j, k in self.ops]
        # s[i] ∈ {0, …, H − p_i}:i 番目の作業の開始時刻(整数。形 (作業の数,))
        self.s = add("s", (len(self.ops),), kind="integer", lb=0, ub=upper)
        # y[e] ∈ {0, 1}:組 e = (a, b) で a を b より先に行うなら 1(形 (組の数,))
        self.y = add("y", (max(1, len(self.pairs)),), kind="binary", ub=1)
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
        """同じ機械の 2 作業は重ならない:s_a − s_b + H y <= H − p_a、s_b − s_a − H y <= −p_b。"""
        p, big, at = self.data.durations, self.horizon, self.index
        for e, (a, b) in enumerate(self.pairs):
            sa, sb, y = self.s[at[a]], self.s[at[b]], self.y[e]
            self.model.add_constraint(sa - sb + y * big <= big - p[a[0]][a[1]], group="no_overlap")
            self.model.add_constraint(sb - sa - y * big <= -p[b[0]][b[1]], group="no_overlap")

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
