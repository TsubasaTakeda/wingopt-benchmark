"""配合問題の割合型の定式化(HiGHS)。変数と制約は mixture_pulp.py と同じ。

数式は docs/problems/blending.md の「定式化」。関連:modelers/highspy_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.highspy_optimizer import HighspyOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.blending.dtos import BlendingInput, BlendingOutput


class MixtureHighspy(HighspyOptimizer[BlendingInput, BlendingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 原料の添字 i = 0..num_ingredients-1、成分の添字 k = 0..num_nutrients-1
        self.ingredients = range(d.num_ingredients)
        self.nutrients = range(d.num_nutrients)
        # x[i] ∈ [0, 上限]:原料 i の配合の割合(連続)
        self.x = [
            self.model.addVariable(lb=0, ub=d.max_shares[i], name=f"x_{i}")
            for i in self.ingredients
        ]

    def _content(self, k: int) -> Expr:
        """成分 k の含有量 Σ_i a[k,i] x[i](0 の係数は省く)。"""
        return self.model.qsum(a * self.x[i] for i, a in enumerate(self.data.contents[k]) if a)

    # ===== 制約 =====

    def _add_nutrient_min_constraint(self) -> None:
        """成分の下限:Σ_i a[k,i] x[i] >= L[k]。"""
        for k in self.nutrients:
            self.model.addConstr(self._content(k) >= self.data.lower[k])

    def _add_nutrient_max_constraint(self) -> None:
        """成分の上限:Σ_i a[k,i] x[i] <= U[k]。"""
        for k in self.nutrients:
            self.model.addConstr(self._content(k) <= self.data.upper[k])

    def _add_total_constraint(self) -> None:
        """割合の合計は 1:Σ_i x[i] = 1。"""
        self.model.addConstr(self.model.qsum(self.x) == 1)

    # ===== 目的項 =====

    def _add_ingredient_cost_objective(self) -> Expr:
        """原料費 Σ_i c_i x[i]。"""
        return self.model.qsum(c * x for c, x in zip(self.data.costs, self.x, strict=True))

    # ===== 解の取り出し =====

    def _extract_output(self) -> BlendingOutput:
        return BlendingOutput(shares=[self.model.val(x) for x in self.x])
