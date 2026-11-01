"""輸送問題の入力 TransportationInput と出力 TransportationOutput。

工場 i(供給量 supplies[i])から店 j(需要量 demands[j])へ、単位あたりの輸送費 costs[i][j] で運ぶ。
出力は工場 i から店 j への輸送量。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class TransportationInput(BaseModel):
    supplies: list[float] = Field(min_length=1)
    demands: list[float] = Field(min_length=1)
    # costs[i][j]:工場 i から店 j へ 1 単位を運ぶ費用
    costs: list[list[float]]

    @model_validator(mode="after")
    def _shapes(self) -> TransportationInput:
        if len(self.costs) != self.num_sources:
            raise ValueError("costs の行の数は工場の数にする")
        if any(len(row) != self.num_sinks for row in self.costs):
            raise ValueError("costs の各行の長さは店の数にする")
        if sum(self.supplies) < sum(self.demands):
            raise ValueError("供給量の合計が需要量の合計より少ない(実行不能)")
        return self

    @property
    def num_sources(self) -> int:
        return len(self.supplies)

    @property
    def num_sinks(self) -> int:
        return len(self.demands)


class TransportationOutput(BaseModel):
    # shipments[i][j]:工場 i から店 j への輸送量
    shipments: list[list[float]]

    def shipped_from(self, i: int) -> float:
        return sum(self.shipments[i])

    def shipped_to(self, j: int) -> float:
        return sum(row[j] for row in self.shipments)
