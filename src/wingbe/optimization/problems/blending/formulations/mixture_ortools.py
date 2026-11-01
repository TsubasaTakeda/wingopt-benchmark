"""配合問題の割合型の定式化(OR-Tools の pywraplp)。変数と制約は mixture_pulp.py と同じ。

GLOP(単体法)・PDLP(一次法)・CLP(Clp を直接)で解く。数式は docs/problems/blending.md の
「定式化」。関連:modelers/ortools_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.ortools_optimizer import OrtoolsOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.blending.dtos import BlendingInput, BlendingOutput


class MixtureOrtools(OrtoolsOptimizer[BlendingInput, BlendingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 原料の添字 i = 0..num_ingredients-1、成分の添字 k = 0..num_nutrients-1
        self.ingredients = range(d.num_ingredients)
        self.nutrients = range(d.num_nutrients)
        # x[i] ∈ [0, 上限]:原料 i の配合の割合(連続)
        self.x = [self.model.NumVar(0, d.max_shares[i], f"x_{i}") for i in self.ingredients]

    def _content(self, k: int) -> Expr:
        """成分 k の含有量 Σ_i a[k,i] x[i](0 の係数は省く)。"""
        return self.model.Sum([a * self.x[i] for i, a in enumerate(self.data.contents[k]) if a])

    # ===== 制約 =====

    def _add_nutrient_min_constraint(self) -> None:
        """成分の下限:Σ_i a[k,i] x[i] >= L[k]。"""
        for k in self.nutrients:
            self.model.Add(self._content(k) >= self.data.lower[k], f"nutrient_min_{k}")

    def _add_nutrient_max_constraint(self) -> None:
        """成分の上限:Σ_i a[k,i] x[i] <= U[k]。"""
        for k in self.nutrients:
            self.model.Add(self._content(k) <= self.data.upper[k], f"nutrient_max_{k}")

    def _add_total_constraint(self) -> None:
        """割合の合計は 1:Σ_i x[i] = 1。"""
        self.model.Add(self.model.Sum(self.x) == 1, "total")

    # ===== 目的項 =====

    def _add_ingredient_cost_objective(self) -> Expr:
        """原料費 Σ_i c_i x[i]。"""
        return self.model.Sum([c * x for c, x in zip(self.data.costs, self.x, strict=True)])

    # ===== 解の取り出し =====

    def _extract_output(self) -> BlendingOutput:
        return BlendingOutput(shares=[x.solution_value() for x in self.x])
