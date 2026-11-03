"""n クイーン問題の 0-1 型の定式化(GLPK)。変数と制約は binary_pulp.py と同じ。

GLPK にはモデラーが無いため、linear_builder.py の LinearModel に書く。数式は
docs/problems/n_queens.md の「定式化」。関連:modelers/glpk_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.glpk_optimizer import GlpkOptimizer
from wingbe.optimization.common.modelers.linear_builder import LinExpr, lin_sum
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.n_queens.dtos import QueensInput, QueensOutput


class BinaryGlpk(GlpkOptimizer[QueensInput, QueensOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 行の添字 i・列の添字 j = 0..n-1
        self.cells = range(self.data.n)
        # x[i, j] ∈ {0, 1}:行 i・列 j にクイーンを置くなら 1
        self.x: dict[tuple[int, int], LinExpr] = {
            (i, j): self.model.add_binary(f"x_{i}_{j}") for i in self.cells for j in self.cells
        }

    def _add_model_structure(self) -> None:
        """どの行にもちょうど 1 つ置く(出力の「行ごとの列」を表す):Σ_j x[i,j] = 1。"""
        for i in self.cells:
            row = lin_sum(self.x[i, j] for j in self.cells)
            self.model.add_constraint(row.equal_to(1), f"row_{i}")

    # ===== 制約 =====

    def _add_column_constraint(self) -> None:
        """どの列にもちょうど 1 つ:Σ_i x[i,j] = 1。"""
        for j in self.cells:
            column = lin_sum(self.x[i, j] for i in self.cells)
            self.model.add_constraint(column.equal_to(1), f"column_{j}")

    def _add_diagonal_constraint(self) -> None:
        """どの斜めの線 D にも高々 1 つ:Σ_{(i,j)∈D} x[i,j] <= 1。"""
        for k, cells in enumerate(self.data.diagonals()):
            self.model.add_constraint(lin_sum(self.x[c] for c in cells) <= 1, f"diagonal_{k}")

    # ===== 目的項 =====

    def _add_placement_cost_objective(self) -> Expr:
        """置いたマスの費用の合計 Σ_ij c_ij x[i,j]。"""
        costs = self.data.costs
        return lin_sum(costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> QueensOutput:
        def column_of(i: int) -> int:
            return next((j for j in self.cells if self.x[i, j].value(self.values) > 0.5), -1)

        return QueensOutput(column_of_row=[column_of(i) for i in self.cells])
