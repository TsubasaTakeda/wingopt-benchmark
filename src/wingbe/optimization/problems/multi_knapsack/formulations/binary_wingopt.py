"""多次元ナップサック問題の 0-1 型の定式化(wingopt)。変数と制約は binary_pulp.py と同じ。

式は配列の演算子(@)で数式とほぼ同じ形に書く。資源の容量は行列の不等式 W x <= b を 1 つで足す。
0-1 変数を使うので wingopt.lp では UNSUPPORTED になる(それも結果として残す)。
数式は docs/problems/multi_knapsack.md の「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput


class BinaryWingopt(WingoptOptimizer[KnapsackInput, KnapsackOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 品物の数 n(添字 j)
        self.n = self.data.num_items
        # x[j] ∈ {0, 1}:品物 j を選ぶなら 1(形 (n, 1) の列ベクトル)
        self.x = self.model.add_vars("x", (self.n, 1), kind="binary", ub=1)

    # ===== 制約 =====

    def _add_capacity_constraint(self) -> None:
        """資源ごとの容量:W x <= b(W は (資源, 品物) の行列、b は列ベクトル)。"""
        capacities = [[b] for b in self.data.capacities]
        self.model.add_constraint(self.data.weights @ self.x <= capacities, group="capacity")

    # ===== 目的項 =====

    def _add_total_value_objective(self) -> Expr:
        """選んだ品物の価値の合計 v^T x(最大化したいので、目的では負の重みで使う)。"""
        return ([self.data.values] @ self.x)[0, 0]

    # ===== 解の取り出し =====

    def _extract_output(self) -> KnapsackOutput:
        return KnapsackOutput(chosen=[v > 0.5 for v in self.evaluate_array(self.x)])
