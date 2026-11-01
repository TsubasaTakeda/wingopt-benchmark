"""施設配置問題の乱数ローダー。施設と顧客を平面上に置き、輸送費をその距離にする。

容量の合計は需要量の合計の capacity_ratio 倍(1 以上なら必ず実行可能)。データは全て整数
(CP-SAT でも同じ問題を解けるように)。関連:dtos.py、spec.py。
"""

from __future__ import annotations

import math
import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.facility_location.dtos import FacilityLocationInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_facilities: int = Field(ge=1)
    num_customers: int = Field(ge=1)
    # 容量の合計 ÷ 需要量の合計(大きいほど施設を少なく開けられる)
    capacity_ratio: float = Field(default=3.0, ge=1.0)
    # 施設の開設費の範囲(輸送費の大きさは、1 単位あたり 0〜141)
    min_fixed_cost: int = Field(default=3000, ge=0)
    max_fixed_cost: int = Field(default=6000, ge=0)
    # 顧客の需要量の範囲
    min_demand: int = Field(default=5, ge=1)
    max_demand: int = Field(default=35, ge=1)


class RandomLoader(DataLoaderBase[RandomParams, FacilityLocationInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> FacilityLocationInput:
        rng = random.Random(seed)
        m, n = params.num_facilities, params.num_customers
        # 施設と顧客の位置(1 辺 100 の正方形の中)
        facilities = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(m)]
        customers = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(n)]
        demands = [float(rng.randint(params.min_demand, params.max_demand)) for _ in range(n)]
        # 容量:乱数の重みで、合計が需要量の合計 × capacity_ratio になるように配る(整数に切り捨て)
        weights = [rng.uniform(0.5, 1.5) for _ in range(m)]
        total = sum(demands) * params.capacity_ratio
        capacities = [float(math.floor(total * w / sum(weights))) for w in weights]
        # 切り捨てで合計が需要量に足りなくならないよう、最後の施設で調整する
        capacities[-1] += max(0.0, sum(demands) - sum(capacities))
        fixed_costs = [
            float(rng.randint(params.min_fixed_cost, params.max_fixed_cost)) for _ in range(m)
        ]
        costs = [[float(round(math.dist(f, c))) for c in customers] for f in facilities]
        return FacilityLocationInput(
            fixed_costs=fixed_costs, capacities=capacities, demands=demands, costs=costs
        )
