"""輸送問題の乱数ローダー。工場と店を平面上に置き、輸送費をその距離にする。

供給量の合計は需要量の合計の supply_ratio 倍(1 以上なら必ず実行可能)。データは全て整数。
関連:dtos.py、spec.py。
"""

from __future__ import annotations

import math
import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.transportation.dtos import TransportationInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_sources: int = Field(ge=1)
    num_sinks: int = Field(ge=1)
    # 供給量の合計 ÷ 需要量の合計(余裕。1 なら過不足なし)
    supply_ratio: float = Field(default=1.2, ge=1.0)
    # 店の需要量の範囲
    min_demand: int = Field(default=10, ge=1)
    max_demand: int = Field(default=100, ge=1)


class RandomLoader(DataLoaderBase[RandomParams, TransportationInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> TransportationInput:
        rng = random.Random(seed)
        # 工場と店の位置(1 辺 100 の正方形の中)
        sources = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(params.num_sources)]
        sinks = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(params.num_sinks)]
        demands = [
            float(rng.randint(params.min_demand, params.max_demand))
            for _ in range(params.num_sinks)
        ]
        # 供給量:乱数の重みで、合計が需要量の合計 × supply_ratio になるように配る(整数に切り捨て)
        weights = [rng.uniform(0.5, 1.5) for _ in range(params.num_sources)]
        total = sum(demands) * params.supply_ratio
        supplies = [float(math.floor(total * w / sum(weights))) for w in weights]
        # 切り捨てで合計が需要量に足りなくならないよう、最後の工場で調整する
        supplies[-1] += max(0.0, sum(demands) - sum(supplies))
        # 輸送費は距離を整数に丸めたもの。データを全て整数にすると、輸送問題は完全単模なので LP の
        # 最適解も整数になり、整数変数しか持たない CP-SAT でも同じ問題を厳密に解ける
        costs = [[float(round(math.dist(s, t))) for t in sinks] for s in sources]
        return TransportationInput(supplies=supplies, demands=demands, costs=costs)
