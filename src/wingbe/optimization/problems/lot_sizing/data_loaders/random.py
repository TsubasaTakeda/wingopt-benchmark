"""ロットサイジングの乱数ローダー。Trigeiro・Thomas・McClain(1989)に近い作り方。

需要は 0〜200、段取りの費用は 50〜950、時間は 10〜50、在庫の費用は 1〜5(どれも整数)。期間の容量は、
平均の需要の合計 ÷ utilization に全製品の段取りの時間を足したもの。欠品を許さないので、毎期全製品を
段取りしても前倒しで需要に間に合うよう、足りない期間の容量を足す(必ず実行可能)。データは全て整数
(CP-SAT でも同じ問題を解けるように)。関連:dtos.py、spec.py。
"""

from __future__ import annotations

import math
import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.lot_sizing.dtos import LotSizingInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_products: int = Field(ge=1)
    num_periods: int = Field(ge=1)
    # 平均の需要の合計 ÷ 段取りを除いた容量(1 に近いほど容量がきつい)
    utilization: float = Field(default=0.8, gt=0, le=1)


class RandomLoader(DataLoaderBase[RandomParams, LotSizingInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> LotSizingInput:
        rng = random.Random(seed)
        n_p, n_t = params.num_products, params.num_periods
        demands = [[float(rng.randint(0, 200)) for _ in range(n_t)] for _ in range(n_p)]
        setup_costs = [float(rng.randint(50, 950)) for _ in range(n_p)]
        setup_times = [float(rng.randint(10, 50)) for _ in range(n_p)]
        holding_costs = [float(rng.randint(1, 5)) for _ in range(n_p)]
        mean_demand = sum(map(sum, demands)) / n_t
        base = float(math.ceil(mean_demand / params.utilization) + sum(setup_times))
        capacities = [base] * n_t
        # 期間 t までの容量(全製品を毎期段取りしたとき)が、期間 t までの需要に足りなければ足す
        made, needed = 0.0, 0.0
        for t in range(n_t):
            needed += sum(demands[p][t] for p in range(n_p))
            made += capacities[t] - sum(setup_times)
            if made < needed:
                capacities[t] += needed - made
                made = needed
        return LotSizingInput(
            demands=demands,
            setup_costs=setup_costs,
            setup_times=setup_times,
            holding_costs=holding_costs,
            capacities=capacities,
        )
