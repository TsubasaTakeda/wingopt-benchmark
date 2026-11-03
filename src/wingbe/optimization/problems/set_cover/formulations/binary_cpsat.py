"""集合被覆問題の 0-1 型の定式化(CP-SAT)。変数と制約は binary_pulp.py と同じ。

費用は整数なので、同じ問題をそのまま解ける。数式は docs/problems/set_cover.md の「定式化」。
関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer, integer_data
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.set_cover.dtos import SetCoverInput, SetCoverOutput


class BinaryCpsat(CpsatOptimizer[SetCoverInput, SetCoverOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 集合の添字 s = 0..num_sets-1(要素の添字は e = 0..num_elements-1)
        self.sets = range(self.data.num_sets)
        # 整数にした費用 c_s
        self.costs = [integer_data(c, "費用") for c in self.data.costs]
        # x[s] ∈ {0, 1}:集合 s を選ぶなら 1
        self.x: list[cp_model.IntVar] = [self.model.new_bool_var(f"x_{s}") for s in self.sets]

    # ===== 制約 =====

    def _add_cover_constraint(self) -> None:
        """どの要素も、選んだ集合のどれかに含まれる:Σ_{s ∋ e} x[s] >= 1。"""
        for covering in self.data.sets_covering:
            self.model.add(sum(self.x[s] for s in covering) >= 1)

    # ===== 目的項 =====

    def _add_set_cost_objective(self) -> Expr:
        """選んだ集合の費用の合計 Σ_s c_s x[s]。"""
        return sum(c * x for c, x in zip(self.costs, self.x, strict=True))

    # ===== 解の取り出し =====

    def _extract_output(self) -> SetCoverOutput:
        return SetCoverOutput(chosen=[bool(self.solver.boolean_value(x)) for x in self.x])
