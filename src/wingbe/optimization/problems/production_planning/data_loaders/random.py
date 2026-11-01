"""生産計画の乱数ローダー。季節で揺れる需要と、平均より少し多いだけの資源の容量を作る。

需要の山では容量が足りないので、前の期間に作り溜める(在庫)か欠品するかを選ぶ問題になる。係数は
小数で、大きさの桁が製品ごとに違う(尺度の調整が効く)。欠品を許すので必ず実行可能。
関連:dtos.py、spec.py。
"""

from __future__ import annotations

import math
import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.production_planning.dtos import ProductionInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_products: int = Field(ge=1)
    num_periods: int = Field(ge=1)
    num_resources: int = Field(default=10, ge=1)
    # 資源の容量 ÷ 需要どおりに作るときの平均の使用量(1 未満なら必ず欠品が出る)
    capacity_ratio: float = Field(default=1.1, gt=0)
    # 製品ごとの需要の大きさの桁の幅(10 のべき。大きいほど係数の桁がばらつく)
    scale_decades: float = Field(default=2.0, ge=0)


class RandomLoader(DataLoaderBase[RandomParams, ProductionInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> ProductionInput:
        rng = random.Random(seed)
        n_p, n_t, n_r = params.num_products, params.num_periods, params.num_resources
        # 製品ごとの需要の大きさ(桁がばらつく)と、季節の揺れ(山の位置は製品ごとに違う)
        scales = [10 ** rng.uniform(0, params.scale_decades) for _ in range(n_p)]
        phases = [rng.uniform(0, 2 * math.pi) for _ in range(n_p)]
        demands = [
            [
                round(scales[p] * (1 + 0.6 * math.sin(2 * math.pi * t / 12 + phases[p]))
                      * rng.uniform(0.8, 1.2), 3)
                for t in range(n_t)
            ]
            for p in range(n_p)
        ]  # fmt: skip
        # 1 単位あたりの資源の使用量は、大きい製品ほど小さい(使用量 × 需要の桁を揃える)
        usage = [
            [round(rng.uniform(0.0, 2.0) / scales[p], 6) if rng.random() < 0.5 else 0.0
             for p in range(n_p)]
            for _ in range(n_r)
        ]  # fmt: skip
        mean_use = [
            sum(usage[r][p] * sum(demands[p]) / n_t for p in range(n_p)) for r in range(n_r)
        ]
        capacities = [
            [round(max(mean_use[r], 1e-3) * params.capacity_ratio, 3)] * n_t for r in range(n_r)
        ]
        production = [round(rng.uniform(1, 10) / scales[p] * 10, 6) for p in range(n_p)]
        return ProductionInput(
            demands=demands,
            production_costs=production,
            holding_costs=[round(c * rng.uniform(0.02, 0.1), 6) for c in production],
            shortage_costs=[round(c * rng.uniform(3, 6), 6) for c in production],
            usage=usage,
            capacities=capacities,
        )
