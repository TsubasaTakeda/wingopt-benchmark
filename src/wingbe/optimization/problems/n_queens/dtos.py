"""n クイーン問題の入力 QueensInput と出力 QueensOutput。

n × n の盤の各行に 1 つずつクイーンを置き、どの 2 つも同じ列・同じ斜めに並ばないようにする。
マス (i, j) に置く費用 costs[i][j] の合計を最小にする(費用が全て 0 なら、
置き方を 1 つ見つける問題)。
出力は行ごとのクイーンの列。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class QueensInput(BaseModel):
    # costs[i][j]:行 i・列 j のマスにクイーンを置く費用(整数。0 以上)
    costs: list[list[int]] = Field(min_length=1)

    @model_validator(mode="after")
    def _square(self) -> QueensInput:
        if any(len(row) != self.n for row in self.costs):
            raise ValueError("costs は n × n にする")
        if any(c < 0 for row in self.costs for c in row):
            raise ValueError("費用は 0 以上にする")
        return self

    @property
    def n(self) -> int:
        return len(self.costs)

    @property
    def has_costs(self) -> bool:
        """費用が 0 でないマスがあるか(無ければ、置き方を 1 つ見つける問題)。"""
        return any(c for row in self.costs for c in row)

    def diagonals(self) -> list[list[tuple[int, int]]]:
        """2 マス以上ある斜めの線(右下がり i − j 一定と、左下がり i + j 一定)のマスの列。"""
        n = self.n
        down = [[(i, i - d) for i in range(n) if 0 <= i - d < n] for d in range(-(n - 1), n)]
        up = [[(i, s - i) for i in range(n) if 0 <= s - i < n] for s in range(2 * n - 1)]
        return [cells for cells in down + up if len(cells) >= 2]


class QueensOutput(BaseModel):
    # column_of_row[i]:行 i のクイーンの列(置いていなければ -1)
    column_of_row: list[int]
