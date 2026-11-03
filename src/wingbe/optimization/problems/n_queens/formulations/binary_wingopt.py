"""n クイーン問題の 0-1 型の定式化(wingopt)。変数と制約は binary_pulp.py と同じ。

行と列は行列の等式(x 1 = 1、1^T x = 1)を 1 本ずつで足す。線形制約だけなので、
wingopt.mip・wingopt.cp・wingopt.ls のどれでも解ける(wingopt.lp は 0-1 変数を扱えず UNSUPPORTED)。
all_different を使う形は column_wingopt.py。数式は docs/problems/n_queens.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.n_queens.dtos import QueensInput, QueensOutput


class BinaryWingopt(WingoptOptimizer[QueensInput, QueensOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 盤の大きさ n(行の添字 i・列の添字 j)
        self.n = self.data.n
        # x[i, j] ∈ {0, 1}:行 i・列 j にクイーンを置くなら 1(形 (n, n))
        self.x = self.model.add_vars("x", (self.n, self.n), kind="binary", ub=1)

    def _add_model_structure(self) -> None:
        """どの行にもちょうど 1 つ置く(出力の「行ごとの列」を表す):x 1 = 1(形 (n, 1))。"""
        ones = [[1.0]] * self.n
        self.model.add_constraint(self.x @ ones == 1, group="row")

    # ===== 制約 =====

    def _add_column_constraint(self) -> None:
        """どの列にもちょうど 1 つ:1^T x = 1(形 (1, n))。"""
        self.model.add_constraint([[1.0] * self.n] @ self.x == 1, group="column")

    def _add_diagonal_constraint(self) -> None:
        """どの斜めの線 D にも高々 1 つ:Σ_{(i,j)∈D} x[i,j] <= 1。"""
        for cells in self.data.diagonals():
            on_line = sum((self.x[i, j] for i, j in cells[1:]), self.x[cells[0]])
            self.model.add_constraint(on_line <= 1, group="diagonal")

    # ===== 目的項 =====

    def _add_placement_cost_objective(self) -> Expr:
        """置いたマスの費用の合計 Σ_ij c_ij x[i,j](要素ごとの積の総和)。"""
        return (self.x * self.data.costs).sum()

    # ===== 解の取り出し =====

    def _extract_output(self) -> QueensOutput:
        # 値は行優先:[i, j] は i * n + j 番目
        values = self.evaluate_array(self.x)
        n = self.n
        columns = [next((j for j in range(n) if values[i * n + j] > 0.5), -1) for i in range(n)]
        return QueensOutput(column_of_row=columns)
