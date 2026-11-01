"""箱詰め問題の乱数ローダー。品物の大きさを [min_size, max_size] の一様乱数で作る。

箱の数の上限 max_bins は First Fit Decreasing(大きい順に、入る最初の箱へ)で詰めた箱の数にする。
関連:dtos.py、spec.py。
"""

from __future__ import annotations

import random

from pydantic import BaseModel, ConfigDict, Field, model_validator

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_items: int = Field(ge=1)
    capacity: int = Field(default=100, ge=1)
    min_size: int = Field(default=10, ge=1)
    max_size: int = Field(default=60, ge=1)

    @model_validator(mode="after")
    def _range(self) -> RandomParams:
        if not self.min_size <= self.max_size <= self.capacity:
            raise ValueError("min_size <= max_size <= capacity にする")
        return self


class RandomLoader(DataLoaderBase[RandomParams, BinPackingInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> BinPackingInput:
        rng = random.Random(seed)
        sizes = [rng.randint(params.min_size, params.max_size) for _ in range(params.num_items)]
        return BinPackingInput(
            capacity=params.capacity,
            sizes=sizes,
            max_bins=first_fit_decreasing(sizes, params.capacity),
        )


def first_fit_decreasing(sizes: list[int], capacity: int) -> int:
    """First Fit Decreasing で詰めたときの箱の数(最適な箱の数の上限)。"""
    free: list[int] = []
    for size in sorted(sizes, reverse=True):
        for b, room in enumerate(free):
            if size <= room:
                free[b] -= size
                break
        else:
            free.append(capacity - size)
    return len(free)
