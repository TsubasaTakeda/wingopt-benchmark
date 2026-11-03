"""多次元ナップサック問題の 0-1 型の定式化(CP-SAT)。変数と制約は binary_pulp.py と同じ。

データは整数なので、同じ問題をそのまま解ける。数式は docs/problems/multi_knapsack.md の「定式化」。
関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer, integer_data
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput


class BinaryCpsat(CpsatOptimizer[KnapsackInput, KnapsackOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 品物の添字 j = 0..num_items-1、資源の添字 k = 0..num_resources-1
        self.items = range(d.num_items)
        self.resources = range(d.num_resources)
        # 整数にしたデータ(価値 v_j・使用量 w_kj・容量 b_k)
        self.item_values = [integer_data(v, "価値") for v in d.values]
        self.weights = [[integer_data(w, "使用量") for w in row] for row in d.weights]
        self.capacities = [integer_data(b, "容量") for b in d.capacities]
        # x[j] ∈ {0, 1}:品物 j を選ぶなら 1
        self.x: list[cp_model.IntVar] = [m.new_bool_var(f"x_{j}") for j in self.items]

    # ===== 制約 =====

    def _add_capacity_constraint(self) -> None:
        """資源ごとの容量:Σ_j w_kj x[j] <= b_k。"""
        for k in self.resources:
            used = sum(self.weights[k][j] * self.x[j] for j in self.items)
            self.model.add(used <= self.capacities[k])

    # ===== 目的項 =====

    def _add_total_value_objective(self) -> Expr:
        """選んだ品物の価値の合計 Σ_j v_j x[j](最大化したいので、目的では負の重みで使う)。"""
        return sum(v * x for v, x in zip(self.item_values, self.x, strict=True))

    # ===== 解の取り出し =====

    def _extract_output(self) -> KnapsackOutput:
        return KnapsackOutput(chosen=[bool(self.solver.boolean_value(x)) for x in self.x])
