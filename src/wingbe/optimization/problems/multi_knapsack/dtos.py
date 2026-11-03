"""多次元ナップサック問題の入力 KnapsackInput と出力 KnapsackOutput。

品物 j(価値 values[j])のどれを選ぶかを決める。資源 k ごとに、選んだ品物の使用量 weights[k][j] の
合計を容量 capacities[k] 以下にする。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class KnapsackInput(BaseModel):
    # values[j]:品物 j の価値
    values: list[float] = Field(min_length=1)
    # weights[k][j]:品物 j が使う資源 k の量
    weights: list[list[float]] = Field(min_length=1)
    # capacities[k]:資源 k の容量
    capacities: list[float]

    @model_validator(mode="after")
    def _shapes(self) -> KnapsackInput:
        if any(len(row) != self.num_items for row in self.weights):
            raise ValueError("weights の各行の長さは品物の数にする")
        if len(self.capacities) != self.num_resources:
            raise ValueError("capacities の長さは資源の数にする")
        return self

    @property
    def num_items(self) -> int:
        return len(self.values)

    @property
    def num_resources(self) -> int:
        return len(self.weights)


class KnapsackOutput(BaseModel):
    # chosen[j]:品物 j を選ぶなら True
    chosen: list[bool]

    def used(self, data: KnapsackInput, k: int) -> float:
        """資源 k の使用量 Σ_j w_kj x_j。"""
        return sum(w for w, c in zip(data.weights[k], self.chosen, strict=True) if c)
