"""n クイーン問題の列型の定式化(wingopt)。変数と制約は column_cpsat.py と同じ。

all_different と element は wingopt.cp・wingopt.ls だけが扱える(wingopt.mip・wingopt.lp では
UNSUPPORTED。それも結果として残す)。数式は docs/problems/n_queens.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.n_queens.dtos import QueensInput, QueensOutput


class ColumnWingopt(WingoptOptimizer[QueensInput, QueensOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 盤の大きさ n(行の添字 i)
        self.n = self.data.n
        # q[i] ∈ {0, …, n−1}:行 i のクイーンの列(整数。形 (n,))
        self.q = self.model.add_vars("q", (self.n,), kind="integer", lb=0, ub=self.n - 1)

    # ===== 制約 =====

    def _add_column_constraint(self) -> None:
        """列が全て違う:all_different(q[0], …, q[n−1])。"""
        self.model.add_all_different(self.q, group="column")

    def _add_diagonal_constraint(self) -> None:
        """斜めに並ばない:all_different(q[i] + i) と all_different(q[i] − i)。"""
        self.model.add_all_different([self.q[i] + i for i in range(self.n)], group="diagonal")
        self.model.add_all_different([self.q[i] - i for i in range(self.n)], group="diagonal")

    # ===== 目的項 =====

    def _add_placement_cost_objective(self) -> Expr:
        """置いたマスの費用の合計 Σ_i c[i, q_i](行ごとに element で取り出す)。

        費用が全て 0 なら、element を足さずに定数 0 を返す(置き方を 1 つ見つける問題)。
        """
        if not self.data.has_costs:
            return self.q[0] * 0
        costs = self.data.costs
        # element が作る、行 i のクイーンを置いたマスの費用の変数 c[i, q_i](整数)
        cost = [self.model.add_element(self.q[i], costs[i], group="cost") for i in range(self.n)]
        return sum(cost[1:], cost[0])

    # ===== 解の取り出し =====

    def _extract_output(self) -> QueensOutput:
        return QueensOutput(column_of_row=[round(v) for v in self.evaluate_array(self.q)])
