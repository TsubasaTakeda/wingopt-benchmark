"""n クイーン問題の列型の定式化(CP-SAT)。q[i] = 行 i のクイーンの列(整数)。

行に 1 つずつは変数の意味で表すので制約が要らない。列と 2 方向の斜めは all_different を 1 本ずつ、
費用は element で c[i, q_i] を取り出す。数式は docs/problems/n_queens.md の「定式化」。
関連:modelers/cpsat_optimizer.py、同じ定式化の wingopt 版(column_wingopt.py)。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.n_queens.dtos import QueensInput, QueensOutput


class ColumnCpsat(CpsatOptimizer[QueensInput, QueensOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 行の添字 i = 0..n-1
        self.rows = range(self.data.n)
        # q[i] ∈ {0, …, n−1}:行 i のクイーンの列(整数)
        self.q: list[cp_model.IntVar] = [
            self.model.new_int_var(0, self.data.n - 1, f"q_{i}") for i in self.rows
        ]

    # ===== 制約 =====

    def _add_column_constraint(self) -> None:
        """列が全て違う:all_different(q[0], …, q[n−1])。"""
        self.model.add_all_different(self.q)

    def _add_diagonal_constraint(self) -> None:
        """斜めに並ばない:all_different(q[i] + i) と all_different(q[i] − i)。"""
        self.model.add_all_different([q + i for i, q in enumerate(self.q)])
        self.model.add_all_different([q - i for i, q in enumerate(self.q)])

    # ===== 目的項 =====

    def _add_placement_cost_objective(self) -> Expr:
        """置いたマスの費用の合計 Σ_i c[i, q_i](行ごとに element で取り出す)。

        費用が全て 0 なら、element を足さずに定数 0 を返す(置き方を 1 つ見つける問題)。
        """
        if not self.data.has_costs:
            return 0 * self.q[0]
        costs = self.data.costs
        # cost[i] ∈ {min_j c_ij, …, max_j c_ij}:行 i のクイーンを置いたマスの費用(整数)
        cost = [
            self.model.new_int_var(min(row), max(row), f"cost_{i}") for i, row in enumerate(costs)
        ]
        for i in self.rows:
            self.model.add_element(self.q[i], costs[i], cost[i])
        return sum(cost)

    # ===== 解の取り出し =====

    def _extract_output(self) -> QueensOutput:
        return QueensOutput(column_of_row=[int(self.solver.value(q)) for q in self.q])
