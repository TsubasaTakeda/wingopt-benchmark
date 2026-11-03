"""集合被覆問題の乱数ローダー。Beasley の OR-Library(scp4〜6)と同じ作り方。

各集合は、要素を確率 density で含む(少なくとも 1 つ)。どの要素も 2 つ以上の集合に含まれるよう、
足りない要素は乱数で選んだ集合に足す。費用は 1〜max_cost の整数(CP-SAT でも同じ問題を解けるように)。
関連:dtos.py、spec.py。
"""

from __future__ import annotations

import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.set_cover.dtos import SetCoverInput

# どの要素も、少なくともこの数の集合に含める
MIN_COVERING = 2


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_elements: int = Field(ge=1)
    num_sets: int = Field(ge=MIN_COVERING)
    # 集合が各要素を含む確率(OR-Library の scp4・scp5 は 0.02)
    density: float = Field(default=0.02, gt=0, le=1)
    # 費用の上限(1〜max_cost の一様乱数)
    max_cost: int = Field(default=100, ge=1)


class RandomLoader(DataLoaderBase[RandomParams, SetCoverInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> SetCoverInput:
        rng = random.Random(seed)
        n, m = params.num_elements, params.num_sets
        members: list[set[int]] = []
        for _ in range(m):
            chosen = {e for e in range(n) if rng.random() < params.density}
            members.append(chosen or {rng.randrange(n)})
        # 2 つ以上の集合に含まれない要素は、まだ含んでいない集合に足す
        for e in range(n):
            covering = [s for s in range(m) if e in members[s]]
            others = [s for s in range(m) if e not in members[s]]
            for s in rng.sample(others, max(0, MIN_COVERING - len(covering))):
                members[s].add(e)
        costs = [float(rng.randint(1, params.max_cost)) for _ in range(m)]
        return SetCoverInput(
            num_elements=n, costs=costs, sets=[sorted(elements) for elements in members]
        )
