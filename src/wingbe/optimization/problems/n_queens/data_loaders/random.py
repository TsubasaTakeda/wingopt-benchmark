"""n クイーン問題の乱数ローダー。費用はマスごとに 0〜max_cost の一様乱数の整数。

max_cost = 0(既定)なら費用は全て 0 で、置き方を 1 つ見つける問題になる(CP の伝播と変数の選び方、
局所探索の規模の伸びを見る)。max_cost > 0 なら、最適な置き方を探す問題になる。関連:dtos.py、
spec.py。
"""

from __future__ import annotations

import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.n_queens.dtos import QueensInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # 盤の大きさ(n = 2・3 は置き方が無いので 4 から)
    n: int = Field(ge=4)
    # マスの費用の上限(0 なら全て 0)
    max_cost: int = Field(default=0, ge=0)


class RandomLoader(DataLoaderBase[RandomParams, QueensInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> QueensInput:
        rng = random.Random(seed)
        n = params.n
        costs = [[rng.randint(0, params.max_cost) for _ in range(n)] for _ in range(n)]
        return QueensInput(costs=costs)
