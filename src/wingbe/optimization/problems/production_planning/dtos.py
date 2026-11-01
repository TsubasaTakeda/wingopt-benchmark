"""多期間の生産計画の入力 ProductionInput と出力 ProductionOutput。

製品 p を期間 t ごとに作り(資源 r を usage[r][p] ずつ使う)、在庫で持ち越して需要 demands[p][t] に
応える。足りない分は欠品(1 単位あたり shortage_costs[p])になる。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class ProductionInput(BaseModel):
    # demands[p][t]:製品 p の期間 t の需要量
    demands: list[list[float]] = Field(min_length=1)
    # 製品 p を 1 単位作る費用・1 期間持ち越す在庫の費用・1 単位欠品したときの費用
    production_costs: list[float]
    holding_costs: list[float]
    shortage_costs: list[float]
    # usage[r][p]:製品 p を 1 単位作るのに使う資源 r の量
    usage: list[list[float]] = Field(min_length=1)
    # capacities[r][t]:資源 r の期間 t の上限
    capacities: list[list[float]]

    @model_validator(mode="after")
    def _shapes(self) -> ProductionInput:
        p, t = self.num_products, self.num_periods
        if any(len(row) != t for row in self.demands):
            raise ValueError("demands の各行の長さは期間の数にする")
        for name in ("production_costs", "holding_costs", "shortage_costs"):
            if len(getattr(self, name)) != p:
                raise ValueError(f"{name} の長さは製品の数にする")
        if any(len(row) != p for row in self.usage):
            raise ValueError("usage の各行の長さは製品の数にする")
        if len(self.capacities) != self.num_resources or any(
            len(row) != t for row in self.capacities
        ):
            raise ValueError("capacities の形は (資源の数, 期間の数) にする")
        return self

    @property
    def num_products(self) -> int:
        return len(self.demands)

    @property
    def num_periods(self) -> int:
        return len(self.demands[0])

    @property
    def num_resources(self) -> int:
        return len(self.usage)


class ProductionOutput(BaseModel):
    # production[p][t]・inventory[p][t]・shortage[p][t]:製品 p の期間 t の生産量・期末在庫・欠品量
    production: list[list[float]]
    inventory: list[list[float]]
    shortage: list[list[float]]
