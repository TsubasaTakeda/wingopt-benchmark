"""多次元ナップサック問題の 0-1 型の定式化(PySCIPOpt)。変数と制約は binary_pulp.py と同じ。

数式は docs/problems/multi_knapsack.md の「定式化」。関連:modelers/pyscipopt_optimizer.py。
"""

from __future__ import annotations

from pyscipopt import Variable, quicksum

from wingbe.optimization.common.modelers.pyscipopt_optimizer import PyscipoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput


class BinaryPyscipopt(PyscipoptOptimizer[KnapsackInput, KnapsackOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 品物の添字 j = 0..num_items-1、資源の添字 k = 0..num_resources-1
        self.items = range(d.num_items)
        self.resources = range(d.num_resources)
        # x[j] ∈ {0, 1}:品物 j を選ぶなら 1
        self.x: list[Variable] = [m.addVar(f"x_{j}", vtype="B") for j in self.items]

    # ===== 制約 =====

    def _add_capacity_constraint(self) -> None:
        """資源ごとの容量:Σ_j w_kj x[j] <= b_k。"""
        weights = self.data.weights
        for k in self.resources:
            used = quicksum(weights[k][j] * self.x[j] for j in self.items)
            self.model.addCons(used <= self.data.capacities[k], name=f"capacity_{k}")

    # ===== 目的項 =====

    def _add_total_value_objective(self) -> Expr:
        """選んだ品物の価値の合計 Σ_j v_j x[j](最大化したいので、目的では負の重みで使う)。"""
        return quicksum(v * x for v, x in zip(self.data.values, self.x, strict=True))

    # ===== 解の取り出し =====

    def _extract_output(self) -> KnapsackOutput:
        return KnapsackOutput(chosen=[self.model.getVal(x) > 0.5 for x in self.x])
