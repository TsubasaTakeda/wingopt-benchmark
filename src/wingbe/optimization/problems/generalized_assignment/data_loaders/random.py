"""一般化割当問題の乱数ローダー。Martello と Toth の型 D(費用と資源が逆に相関する、解きにくい型)。

資源 a_ij は 1〜100、費用は 111 − a_ij に −10〜10 を足したもの(資源を多く使う担当ほど安い)、
容量は資源の平均の tightness 倍(Σ_j a_ij / 担当の数 × tightness)。仕事を資源の最も少ない担当に
割り当てた解が必ず容量に収まるよう、容量はその負荷以上にする(必ず実行可能)。データは全て整数
(CP-SAT でも同じ問題を解けるように)。関連:dtos.py、spec.py。
"""

from __future__ import annotations

import math
import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.generalized_assignment.dtos import GapInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_agents: int = Field(ge=1)
    num_jobs: int = Field(ge=1)
    # 容量 ÷ 担当ごとの資源の平均(型 D は 0.8。小さいほど容量がきつい)
    tightness: float = Field(default=0.8, gt=0)


class RandomLoader(DataLoaderBase[RandomParams, GapInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> GapInput:
        rng = random.Random(seed)
        m, n = params.num_agents, params.num_jobs
        resources = [[rng.randint(1, 100) for _ in range(n)] for _ in range(m)]
        costs = [[111 - a + rng.randint(-10, 10) for a in row] for row in resources]
        # 仕事 j を資源の最も少ない担当に割り当てたときの、担当ごとの負荷
        lightest = [min(range(m), key=lambda i, j=j: resources[i][j]) for j in range(n)]
        loads = [sum(resources[i][j] for j in range(n) if lightest[j] == i) for i in range(m)]
        capacities = [
            float(max(math.floor(params.tightness * sum(resources[i]) / m), loads[i]))
            for i in range(m)
        ]
        return GapInput(
            costs=[[float(c) for c in row] for row in costs],
            resources=[[float(a) for a in row] for row in resources],
            capacities=capacities,
        )
