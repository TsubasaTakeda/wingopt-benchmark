"""配合問題の乱数ローダー。密な含有量の行列と、必ず実行可能な成分の範囲を作る。

乱数で選んだ配合 x0(合計 1)の含有量 A x0 の ±tolerance を成分の範囲にするので、x0 は必ず条件を
満たす(実行可能)。行列の非零の割合は density。関連:dtos.py、spec.py。
"""

from __future__ import annotations

import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.blending.dtos import BlendingInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_ingredients: int = Field(ge=2)
    num_nutrients: int = Field(ge=1)
    # 含有量の行列の非零の割合(1 なら全て非零の密な行列)
    density: float = Field(default=0.6, gt=0, le=1)
    # 成分の範囲の幅(基準の含有量に対する割合)
    tolerance: float = Field(default=0.05, gt=0)


class RandomLoader(DataLoaderBase[RandomParams, BlendingInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> BlendingInput:
        rng = random.Random(seed)
        n, m = params.num_ingredients, params.num_nutrients
        contents = [
            [round(rng.uniform(0, 10), 4) if rng.random() < params.density else 0.0
             for _ in range(n)]
            for _ in range(m)
        ]  # fmt: skip
        # 基準の配合 x0(合計 1)。この含有量の前後に成分の範囲を置く
        weights = [rng.expovariate(1.0) for _ in range(n)]
        x0 = [w / sum(weights) for w in weights]
        base = [sum(a * x for a, x in zip(row, x0, strict=True)) for row in contents]
        tol = params.tolerance
        return BlendingInput(
            costs=[round(rng.uniform(1, 20), 4) for _ in range(n)],
            # 割合の上限は x0 より大きくして、x0 が上限を満たすようにする
            max_shares=[round(min(1.0, max(3 * x, 0.05)), 6) for x in x0],
            contents=contents,
            lower=[round(b * (1 - tol), 6) for b in base],
            upper=[round(b * (1 + tol), 6) for b in base],
        )
