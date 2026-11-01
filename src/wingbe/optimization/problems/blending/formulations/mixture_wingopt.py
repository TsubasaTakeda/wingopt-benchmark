"""配合問題の割合型の定式化(wingopt)。変数と制約は mixture_pulp.py と同じ。

成分の制約は行列の不等式 L <= A x <= U を 1 つ(連鎖比較)で書く。数式は docs/problems/blending.md の
「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.blending.dtos import BlendingInput, BlendingOutput


class MixtureWingopt(WingoptOptimizer[BlendingInput, BlendingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 原料の数 n(添字 i)
        self.n = d.num_ingredients
        # x[i] ∈ [0, 上限]:原料 i の配合の割合(連続。形 (n, 1) の列ベクトル)
        self.x = self.model.add_vars("x", (self.n, 1), ub=d.max_shares)

    def _contents(self) -> Expr:
        """成分ごとの含有量 A x(形 (成分の数, 1))。"""
        return self.data.contents @ self.x

    # ===== 制約 =====

    def _add_nutrient_min_constraint(self) -> None:
        """成分の下限:A x >= L。"""
        lower = [[v] for v in self.data.lower]
        self.model.add_constraint(self._contents() >= lower, group="nutrient_min")

    def _add_nutrient_max_constraint(self) -> None:
        """成分の上限:A x <= U。"""
        upper = [[v] for v in self.data.upper]
        self.model.add_constraint(self._contents() <= upper, group="nutrient_max")

    def _add_total_constraint(self) -> None:
        """割合の合計は 1:1^T x = 1。"""
        self.model.add_constraint(self.x.sum() == 1, group="total")

    # ===== 目的項 =====

    def _add_ingredient_cost_objective(self) -> Expr:
        """原料費 c^T x。"""
        return ([self.data.costs] @ self.x).sum()

    # ===== 解の取り出し =====

    def _extract_output(self) -> BlendingOutput:
        return BlendingOutput(shares=self.evaluate_array(self.x))
