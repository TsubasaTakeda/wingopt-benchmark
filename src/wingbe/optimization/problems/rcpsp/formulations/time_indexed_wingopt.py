"""RCPSP の時刻添字型の定式化(wingopt)。変数と制約は time_indexed_pulp.py と同じ。

作業ごとに開始時刻の候補の数が違うので、x は (作業, 時刻) の組を 1 本の列に並べて持つ。線形制約と
整数・0-1 変数だけなので、wingopt.mip・wingopt.cp・wingopt.ls のどれでも解ける(wingopt.lp は
UNSUPPORTED)。区間と cumulative を使う形は interval_wingopt.py。
数式は docs/problems/rcpsp.md の「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput


class TimeIndexedWingopt(WingoptOptimizer[RcpspInput, RcpspOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.model.add_vars
        # 作業の添字 j = 0..num_tasks-1、時刻の添字 t = 0..H−1
        self.tasks, self.times = range(d.num_tasks), range(d.horizon)
        # 1 本の列に並べた (作業 j, 開始時刻 t) の位置(x の index[j, t] 番目)
        cells = [(j, t) for j in self.tasks for t in d.start_times(j)]
        self.index = {cell: i for i, cell in enumerate(cells)}
        # x[i] ∈ {0, 1}:i 番目の組 (j, t) で、作業 j を時刻 t に始めるなら 1(形 (組の数,))
        self.x = add("x", (len(cells),), kind="binary", ub=1)
        # C ∈ {0, …, H}:全ての作業が終わる時刻(makespan。整数。形 (1,))
        self.c = add("makespan", (1,), kind="integer", lb=0, ub=d.horizon)
        # S_j = Σ_t t x[j,t]:作業 j の開始時刻(式)
        self.start = [
            _total([self.x[self.index[j, t]] * t for t in d.start_times(j)]) for j in self.tasks
        ]

    def _add_model_structure(self) -> None:
        """どの作業もちょうど 1 回始める:Σ_t x[j,t] = 1。"""
        for j in self.tasks:
            starts = _total([self.x[self.index[j, t]] for t in self.data.start_times(j)])
            self.model.add_constraint(starts == 1, group="once")

    # ===== 制約 =====

    def _add_precedence_constraint(self) -> None:
        """先行関係:S_i − S_j <= −p_i(作業 i が終わってから j を始める)。"""
        p = self.data.durations
        for i, j in self.data.precedences:
            self.model.add_constraint(self.start[i] - self.start[j] <= -p[i], group="precedence")

    def _add_resource_constraint(self) -> None:
        """資源の容量:Σ_j r_jk Σ_{t−p_j<τ<=t} x[j,τ] <= R_k(時刻 t・資源 k ごと)。"""
        d = self.data
        for k, capacity in enumerate(d.capacities):
            users = [j for j in self.tasks if d.demands[j][k] > 0]
            for t in self.times:
                used = [
                    self.x[self.index[j, tau]] * d.demands[j][k]
                    for j in users
                    for tau in d.running_starts(j, t)
                ]
                if used:
                    self.model.add_constraint(_total(used) <= capacity, group="resource")

    def _add_completion_constraint(self) -> None:
        """全ての作業は makespan までに終わる:S_j − C <= −p_j。"""
        for j in self.tasks:
            ends = self.start[j] - self.c[0] <= -self.data.durations[j]
            self.model.add_constraint(ends, group="completion")

    # ===== 目的項 =====

    def _add_makespan_objective(self) -> Expr:
        """全ての作業が終わる時刻 C。"""
        return self.c[0]

    # ===== 解の取り出し =====

    def _extract_output(self) -> RcpspOutput:
        values = self.evaluate_array(self.x)

        def start_of(j: int) -> int:
            times = self.data.start_times(j)
            return next((t for t in times if values[self.index[j, t]] > 0.5), -1)

        return RcpspOutput(
            starts=[start_of(j) for j in self.tasks],
            makespan=round(self.evaluate_array(self.c)[0]),
        )


def _total(terms: list[Expr]) -> Expr:
    """式の和(1 つ以上)。"""
    return sum(terms[1:], terms[0])
