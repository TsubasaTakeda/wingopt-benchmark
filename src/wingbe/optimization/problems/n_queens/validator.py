"""n クイーン問題の検証。制約(列が全て違う・斜めに並ばない)を確かめ、目的項(置いたマスの費用)を
出力から求め直す。行に 1 つずつは出力の形(行ごとの列)で表している。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from collections import Counter

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.n_queens.dtos import QueensInput, QueensOutput

Data = QueensInput
Out = QueensOutput


class QueensValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_column_constraint(self, data: Data, output: Out) -> list[str]:
        """どの行にもクイーンが盤の中にあり、どの列にもちょうど 1 つ。"""
        if len(output.column_of_row) != data.n:
            return [f"出力の行の数 {len(output.column_of_row)} が n = {data.n} と違う"]
        problems = [
            f"行 {i} のクイーンの列 {j} が盤の外"
            for i, j in enumerate(output.column_of_row)
            if not 0 <= j < data.n
        ]
        counts = Counter(output.column_of_row)
        problems += [f"列 {j} にクイーンが {k} 個" for j, k in sorted(counts.items()) if k > 1]
        return problems

    def _check_diagonal_constraint(self, data: Data, output: Out) -> list[str]:
        """どの 2 つのクイーンも、同じ斜めの線に並ばない。"""
        down = Counter(j - i for i, j in enumerate(output.column_of_row))
        up = Counter(i + j for i, j in enumerate(output.column_of_row))
        return [
            f"右下がりの斜め(列 − 行 = {d})に {k} 個" for d, k in sorted(down.items()) if k > 1
        ] + [f"左下がりの斜め(行 + 列 = {s})に {k} 個" for s, k in sorted(up.items()) if k > 1]

    # ===== 目的項 =====

    def _compute_placement_cost_objective(self, data: Data, output: Out) -> float:
        """クイーンを置いたマスの費用の合計 Σ_i c[i, q_i]。"""
        return float(
            sum(data.costs[i][j] for i, j in enumerate(output.column_of_row) if 0 <= j < data.n)
        )
