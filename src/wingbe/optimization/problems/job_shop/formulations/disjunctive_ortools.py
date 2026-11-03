"""ジョブショップの選言型の定式化(OR-Tools の pywraplp)。

変数と制約は disjunctive_pulp.py と同じ。GLOP・PDLP・CLP は LP 専用なので、整数・0-1 変数を使う
このモデルは UNSUPPORTED になる(それも結果として残す)。
数式は docs/problems/job_shop.md の「定式化」。関連:modelers/ortools_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.ortools_optimizer import OrtoolsOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.job_shop.dtos import JobShopInput, JobShopOutput


class DisjunctiveOrtools(OrtoolsOptimizer[JobShopInput, JobShopOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 作業 (j, k) の添字、同じ機械の作業の組 (a, b) の添字 e、時刻の上限 H(大きな M にも使う)
        self.ops, self.pairs, self.horizon = d.operations, d.machine_pairs(), d.horizon
        p = d.durations
        # s[j, k] ∈ {0, …, H − p_jk}:作業 (j, k) の開始時刻(整数)
        self.s = {(j, k): m.IntVar(0, self.horizon - p[j][k], f"s_{j}_{k}") for j, k in self.ops}
        # y[e] ∈ {0, 1}:組 e = (a, b) で a を b より先に行うなら 1
        self.y = [m.BoolVar(f"y_{e}") for e in range(len(self.pairs))]
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数)
        self.c = m.IntVar(0, self.horizon, "makespan")

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """仕事の中の順序:s[j,k] + p_jk <= s[j,k+1]。"""
        p = self.data.durations
        for j, k in self.ops:
            if k + 1 < len(p[j]):
                follow = self.s[j, k] + p[j][k] <= self.s[j, k + 1]
                self.model.Add(follow, f"precedence_{j}_{k}")

    def _add_no_overlap_constraint(self) -> None:
        """同じ機械の 2 作業は重ならない:s_a + p_a <= s_b + H(1 − y)、s_b + p_b <= s_a + H y。"""
        p, big = self.data.durations, self.horizon
        for e, (a, b) in enumerate(self.pairs):
            sa, sb, y = self.s[a], self.s[b], self.y[e]
            self.model.Add(sa + p[a[0]][a[1]] <= sb + big * (1 - y), f"before_{e}")
            self.model.Add(sb + p[b[0]][b[1]] <= sa + big * y, f"after_{e}")

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:s[j,k] + p_jk <= C。"""
        p = self.data.durations
        for j, k in self.ops:
            self.model.Add(self.s[j, k] + p[j][k] <= self.c, f"completion_{j}_{k}")

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return self.model.Sum([self.c])

    # ===== 解の取り出し =====

    def _extract_output(self) -> JobShopOutput:
        starts = [[round(self.s[j, k].solution_value()) for k in range(len(row))]
                  for j, row in enumerate(self.data.durations)]  # fmt: skip
        return JobShopOutput(starts=starts, makespan=round(self.c.solution_value()))
