"""多次元ナップサック問題の 0-1 型の定式化(OR-Tools の pywraplp)。

変数と制約は binary_pulp.py と同じ。GLOP・PDLP・CLP は LP 専用なので、0-1 変数を使う
このモデルは UNSUPPORTED になる(それも結果として残す)。
数式は docs/problems/multi_knapsack.md の「定式化」。関連:modelers/ortools_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.ortools_optimizer import OrtoolsOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput


class BinaryOrtools(OrtoolsOptimizer[KnapsackInput, KnapsackOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 品物の添字 j = 0..num_items-1、資源の添字 k = 0..num_resources-1
        self.items = range(d.num_items)
        self.resources = range(d.num_resources)
        # x[j] ∈ {0, 1}:品物 j を選ぶなら 1
        self.x = [m.BoolVar(f"x_{j}") for j in self.items]

    # ===== 制約 =====

    def _add_capacity_constraint(self) -> None:
        """資源ごとの容量:Σ_j w_kj x[j] <= b_k。"""
        weights = self.data.weights
        for k in self.resources:
            used = self.model.Sum([weights[k][j] * self.x[j] for j in self.items])
            self.model.Add(used <= self.data.capacities[k], f"capacity_{k}")

    # ===== 目的項 =====

    def _add_total_value_objective(self) -> Expr:
        """選んだ品物の価値の合計 Σ_j v_j x[j](最大化したいので、目的では負の重みで使う)。"""
        return self.model.Sum([v * x for v, x in zip(self.data.values, self.x, strict=True)])

    # ===== 解の取り出し =====

    def _extract_output(self) -> KnapsackOutput:
        return KnapsackOutput(chosen=[x.solution_value() > 0.5 for x in self.x])
