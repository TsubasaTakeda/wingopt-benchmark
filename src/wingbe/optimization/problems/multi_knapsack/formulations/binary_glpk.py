"""多次元ナップサック問題の 0-1 型の定式化(GLPK)。変数と制約は binary_pulp.py と同じ。

GLPK にはモデラーが無いため、linear_builder.py の LinearModel に書く。数式は
docs/problems/multi_knapsack.md の「定式化」。関連:modelers/glpk_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.glpk_optimizer import GlpkOptimizer
from wingbe.optimization.common.modelers.linear_builder import LinExpr, lin_sum
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput


class BinaryGlpk(GlpkOptimizer[KnapsackInput, KnapsackOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 品物の添字 j = 0..num_items-1、資源の添字 k = 0..num_resources-1
        self.items = range(d.num_items)
        self.resources = range(d.num_resources)
        # x[j] ∈ {0, 1}:品物 j を選ぶなら 1
        self.x: list[LinExpr] = [m.add_binary(f"x_{j}") for j in self.items]

    # ===== 制約 =====

    def _add_capacity_constraint(self) -> None:
        """資源ごとの容量:Σ_j w_kj x[j] <= b_k。"""
        weights = self.data.weights
        for k in self.resources:
            used = lin_sum(weights[k][j] * self.x[j] for j in self.items)
            self.model.add_constraint(used <= self.data.capacities[k], f"capacity_{k}")

    # ===== 目的項 =====

    def _add_total_value_objective(self) -> Expr:
        """選んだ品物の価値の合計 Σ_j v_j x[j](最大化したいので、目的では負の重みで使う)。"""
        return lin_sum(v * x for v, x in zip(self.data.values, self.x, strict=True))

    # ===== 解の取り出し =====

    def _extract_output(self) -> KnapsackOutput:
        return KnapsackOutput(chosen=[x.value(self.values) > 0.5 for x in self.x])
