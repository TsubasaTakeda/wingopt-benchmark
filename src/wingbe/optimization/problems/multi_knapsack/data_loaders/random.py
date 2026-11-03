"""多次元ナップサック問題の乱数ローダー。Chu と Beasley(1998)の作り方で、価値と使用量が相関する。

使用量 w_kj は 1〜1000、容量は使用量の合計の tightness 倍、価値は資源の平均の使用量に 0〜500 を
足したもの(使用量の多い品物ほど価値も高く、LP 緩和が解きにくい)。データは全て整数(CP-SAT でも
同じ問題を解けるように)。関連:dtos.py、spec.py。
"""

from __future__ import annotations

import math
import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_items: int = Field(ge=1)
    num_resources: int = Field(ge=1)
    # 容量 ÷ 使用量の合計(小さいほど選べる品物が少なく、解きにくい)
    tightness: float = Field(default=0.5, gt=0, lt=1)


class RandomLoader(DataLoaderBase[RandomParams, KnapsackInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> KnapsackInput:
        rng = random.Random(seed)
        n, m = params.num_items, params.num_resources
        weights = [[float(rng.randint(1, 1000)) for _ in range(n)] for _ in range(m)]
        capacities = [float(math.floor(params.tightness * sum(row))) for row in weights]
        values = [
            float(round(sum(weights[k][j] for k in range(m)) / m + rng.randint(0, 500)))
            for j in range(n)
        ]
        return KnapsackInput(values=values, weights=weights, capacities=capacities)
