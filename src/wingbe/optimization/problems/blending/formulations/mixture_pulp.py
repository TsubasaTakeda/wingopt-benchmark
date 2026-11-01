"""配合問題の割合型の定式化(PuLP)。原料の割合 x を連続変数とする LP(制約行列は密)。

数式は docs/problems/blending.md の「定式化」。関連:modelers/pulp_optimizer.py、
同じ定式化の他のモデラー版(mixture_*.py)。
"""

from __future__ import annotations

import pulp

from wingbe.optimization.common.modelers.pulp_optimizer import PulpOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.blending.dtos import BlendingInput, BlendingOutput


class MixturePulp(PulpOptimizer[BlendingInput, BlendingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 原料の添字 i = 0..num_ingredients-1、成分の添字 k = 0..num_nutrients-1
        self.ingredients = range(d.num_ingredients)
        self.nutrients = range(d.num_nutrients)
        # x[i] ∈ [0, 上限]:原料 i の配合の割合(連続)
        self.x: list[pulp.LpVariable] = [
            self.prob.add_variable(f"x_{i}", 0, d.max_shares[i]) for i in self.ingredients
        ]

    def _content(self, k: int) -> Expr:
        """成分 k の含有量 Σ_i a[k,i] x[i](0 の係数は省く)。"""
        return pulp.lpSum(a * self.x[i] for i, a in enumerate(self.data.contents[k]) if a)

    # ===== 制約 =====

    def _add_nutrient_min_constraint(self) -> None:
        """成分の下限:Σ_i a[k,i] x[i] >= L[k]。"""
        for k in self.nutrients:
            self.prob += (self._content(k) >= self.data.lower[k], f"nutrient_min_{k}")

    def _add_nutrient_max_constraint(self) -> None:
        """成分の上限:Σ_i a[k,i] x[i] <= U[k]。"""
        for k in self.nutrients:
            self.prob += (self._content(k) <= self.data.upper[k], f"nutrient_max_{k}")

    def _add_total_constraint(self) -> None:
        """割合の合計は 1:Σ_i x[i] = 1。"""
        self.prob += (pulp.lpSum(self.x) == 1, "total")

    # ===== 目的項 =====

    def _add_ingredient_cost_objective(self) -> Expr:
        """原料費 Σ_i c_i x[i]。"""
        return pulp.lpSum(c * x for c, x in zip(self.data.costs, self.x, strict=True))

    # ===== 解の取り出し =====

    def _extract_output(self) -> BlendingOutput:
        return BlendingOutput(shares=[x.value() or 0.0 for x in self.x])
