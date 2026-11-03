"""ジョブショップスケジューリング問題の乱数ローダー。Taillard(1993)の作り方に倣う。

どの仕事も全ての機械を 1 回ずつ、仕事ごとに乱数で並べた順に回る。作業の時間は 1〜max_duration の
一様乱数の整数(Taillard は 1〜99)。関連:dtos.py、spec.py。
"""

from __future__ import annotations

import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.job_shop.dtos import JobShopInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_jobs: int = Field(ge=1)
    num_machines: int = Field(ge=1)
    # 作業の時間の上限
    max_duration: int = Field(default=99, ge=1)


class RandomLoader(DataLoaderBase[RandomParams, JobShopInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> JobShopInput:
        rng = random.Random(seed)
        machines: list[list[int]] = []
        durations: list[list[int]] = []
        for _ in range(params.num_jobs):
            order = list(range(params.num_machines))
            rng.shuffle(order)
            machines.append(order)
            durations.append([rng.randint(1, params.max_duration) for _ in order])
        return JobShopInput(machines=machines, durations=durations)
