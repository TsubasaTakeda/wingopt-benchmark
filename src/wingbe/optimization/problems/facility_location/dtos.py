"""施設配置問題の入力 FacilityLocationInput と出力 FacilityLocationOutput。

施設 i(開設費 fixed_costs[i]・容量 capacities[i])のうちどれを開き、顧客 j(需要量 demands[j])へ
単位あたりの輸送費 costs[i][j] でどれだけ運ぶかを決める。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class FacilityLocationInput(BaseModel):
    fixed_costs: list[float] = Field(min_length=1)
    capacities: list[float] = Field(min_length=1)
    demands: list[float] = Field(min_length=1)
    # costs[i][j]:施設 i から顧客 j へ 1 単位を運ぶ費用
    costs: list[list[float]]

    @model_validator(mode="after")
    def _shapes(self) -> FacilityLocationInput:
        if len(self.capacities) != self.num_facilities:
            raise ValueError("capacities の長さは施設の数にする")
        if len(self.costs) != self.num_facilities:
            raise ValueError("costs の行の数は施設の数にする")
        if any(len(row) != self.num_customers for row in self.costs):
            raise ValueError("costs の各行の長さは顧客の数にする")
        if sum(self.capacities) < sum(self.demands):
            raise ValueError("容量の合計が需要量の合計より少ない(実行不能)")
        return self

    @property
    def num_facilities(self) -> int:
        return len(self.fixed_costs)

    @property
    def num_customers(self) -> int:
        return len(self.demands)

    def route_limit(self, i: int, j: int) -> float:
        """施設 i から顧客 j へ運べる量の上限 min(容量, 需要量)。"""
        return min(self.capacities[i], self.demands[j])


class FacilityLocationOutput(BaseModel):
    # open_facilities[i]:施設 i を開くなら True
    open_facilities: list[bool]
    # shipments[i][j]:施設 i から顧客 j への輸送量
    shipments: list[list[float]]

    def shipped_from(self, i: int) -> float:
        return sum(self.shipments[i])

    def shipped_to(self, j: int) -> float:
        return sum(row[j] for row in self.shipments)
