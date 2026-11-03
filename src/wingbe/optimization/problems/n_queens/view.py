"""n クイーン問題の見せ方。指標(費用の合計・取り合うクイーンの組の数)と、行ごとのクイーンの位置。
関連:common/output_view_base.py。
"""

from __future__ import annotations

from itertools import combinations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.n_queens.dtos import QueensInput, QueensOutput


class QueensView(OutputViewBase[QueensInput, QueensOutput]):
    def size(self, data: QueensInput) -> dict[str, int]:
        return {"n": data.n}

    def metrics(self, data: QueensInput, output: QueensOutput) -> dict[str, float]:
        placed = [(i, j) for i, j in enumerate(output.column_of_row) if 0 <= j < data.n]
        attacks = sum(
            1 for (i, a), (k, b) in combinations(placed, 2) if a == b or abs(a - b) == abs(i - k)
        )
        return {
            "placement_cost": float(sum(data.costs[i][j] for i, j in placed)),
            "num_attacking_pairs": float(attacks),
        }

    def segments(self, data: QueensInput, output: QueensOutput) -> list[Segment]:
        """行を 1 本の帯、クイーンを幅 1 の棒にする(横軸は列)。大きな盤は先頭の 30 行だけ。"""
        return [
            Segment(lane=f"行 {i}", start=j, end=j + 1, label=f"{j}")
            for i, j in enumerate(output.column_of_row[:30])
            if 0 <= j < data.n
        ]
