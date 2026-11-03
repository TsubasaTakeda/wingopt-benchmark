"""多次元ナップサック問題の 0-1 型の定式化(PuLP)。x[j] = 品物 j を選ぶ(0-1)。

数式は docs/problems/multi_knapsack.md の「定式化」。関連:modelers/pulp_optimizer.py、
同じ定式化の他のモデラー版(binary_*.py)。
"""

from __future__ import annotations

import pulp

from wingbe.optimization.common.modelers.pulp_optimizer import PulpOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput


class BinaryPulp(PulpOptimizer[KnapsackInput, KnapsackOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 品物の添字 j = 0..num_items-1、資源の添字 k = 0..num_resources-1
        self.items = range(d.num_items)
        self.resources = range(d.num_resources)
        # x[j] ∈ {0, 1}:品物 j を選ぶなら 1
        self.x: list[pulp.LpVariable] = [
            self.prob.add_variable(f"x_{j}", cat="Binary") for j in self.items
        ]

    # ===== 制約 =====

    def _add_capacity_constraint(self) -> None:
        """資源ごとの容量:Σ_j w_kj x[j] <= b_k。"""
        weights = self.data.weights
        for k in self.resources:
            used = pulp.lpSum(weights[k][j] * self.x[j] for j in self.items)
            self.prob += (used <= self.data.capacities[k], f"capacity_{k}")

    # ===== 目的項 =====

    def _add_total_value_objective(self) -> Expr:
        """選んだ品物の価値の合計 Σ_j v_j x[j](最大化したいので、目的では負の重みで使う)。"""
        return pulp.lpSum(v * x for v, x in zip(self.data.values, self.x, strict=True))

    # ===== 解の取り出し =====

    def _extract_output(self) -> KnapsackOutput:
        return KnapsackOutput(chosen=[(x.value() or 0) > 0.5 for x in self.x])
