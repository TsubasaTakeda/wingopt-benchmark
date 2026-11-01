"""配合問題の入力 BlendingInput と出力 BlendingOutput。

原料 i(1 単位あたりの費用 costs[i]、配合の割合の上限 max_shares[i])を混ぜて 1 単位の製品を作る。
成分 k の含有量 Σ_i contents[k][i] x_i は [lower[k], upper[k]] に入れる。出力は原料ごとの割合。
関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class BlendingInput(BaseModel):
    costs: list[float] = Field(min_length=1)
    max_shares: list[float]
    # contents[k][i]:原料 i の 1 単位に含まれる成分 k の量(密な行列。0 の要素もある)
    contents: list[list[float]] = Field(min_length=1)
    # 成分 k の含有量の下限・上限
    lower: list[float]
    upper: list[float]

    @model_validator(mode="after")
    def _shapes(self) -> BlendingInput:
        n, m = self.num_ingredients, self.num_nutrients
        if len(self.max_shares) != n:
            raise ValueError("max_shares の長さは原料の数にする")
        if any(len(row) != n for row in self.contents):
            raise ValueError("contents の各行の長さは原料の数にする")
        if len(self.lower) != m or len(self.upper) != m:
            raise ValueError("lower・upper の長さは成分の数にする")
        return self

    @property
    def num_ingredients(self) -> int:
        return len(self.costs)

    @property
    def num_nutrients(self) -> int:
        return len(self.contents)


class BlendingOutput(BaseModel):
    # shares[i]:原料 i の配合の割合
    shares: list[float]

    def content(self, data: BlendingInput, k: int) -> float:
        """成分 k の含有量。"""
        return sum(a * x for a, x in zip(data.contents[k], self.shares, strict=True))
