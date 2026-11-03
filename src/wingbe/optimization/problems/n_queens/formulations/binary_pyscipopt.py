"""n クイーン問題の 0-1 型の定式化(PySCIPOpt)。変数と制約は binary_pulp.py と同じ。

数式は docs/problems/n_queens.md の「定式化」。関連:modelers/pyscipopt_optimizer.py。
"""

from __future__ import annotations

from pyscipopt import quicksum

from wingbe.optimization.common.modelers.pyscipopt_optimizer import PyscipoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.n_queens.dtos import QueensInput, QueensOutput


class BinaryPyscipopt(PyscipoptOptimizer[QueensInput, QueensOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 行の添字 i・列の添字 j = 0..n-1
        self.cells = range(self.data.n)
        # x[i, j] ∈ {0, 1}:行 i・列 j にクイーンを置くなら 1
        self.x = {
            (i, j): self.model.addVar(f"x_{i}_{j}", vtype="B")
            for i in self.cells
            for j in self.cells
        }

    def _add_model_structure(self) -> None:
        """どの行にもちょうど 1 つ置く(出力の「行ごとの列」を表す):Σ_j x[i,j] = 1。"""
        for i in self.cells:
            self.model.addCons(quicksum(self.x[i, j] for j in self.cells) == 1, name=f"row_{i}")

    # ===== 制約 =====

    def _add_column_constraint(self) -> None:
        """どの列にもちょうど 1 つ:Σ_i x[i,j] = 1。"""
        for j in self.cells:
            used = quicksum(self.x[i, j] for i in self.cells)
            self.model.addCons(used == 1, name=f"column_{j}")

    def _add_diagonal_constraint(self) -> None:
        """どの斜めの線 D にも高々 1 つ:Σ_{(i,j)∈D} x[i,j] <= 1。"""
        for k, cells in enumerate(self.data.diagonals()):
            self.model.addCons(quicksum(self.x[c] for c in cells) <= 1, name=f"diagonal_{k}")

    # ===== 目的項 =====

    def _add_placement_cost_objective(self) -> Expr:
        """置いたマスの費用の合計 Σ_ij c_ij x[i,j]。"""
        costs = self.data.costs
        return quicksum(costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> QueensOutput:
        def column_of(i: int) -> int:
            return next((j for j in self.cells if self.model.getVal(self.x[i, j]) > 0.5), -1)

        return QueensOutput(column_of_row=[column_of(i) for i in self.cells])
