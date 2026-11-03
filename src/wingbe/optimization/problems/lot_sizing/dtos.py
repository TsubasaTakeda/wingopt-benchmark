"""ロットサイジングの入力 LotSizingInput と出力 LotSizingOutput。

製品 p を期間 t に作るには段取り(費用 setup_costs[p]・時間 setup_times[p])が要る。1 単位を作るのに
1 の時間を使い、段取りの時間と合わせて期間の容量 capacities[t] 以下にする。在庫は 1 単位 1 期間
あたり holding_costs[p]。欠品は許さない。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class LotSizingInput(BaseModel):
    # demands[p][t]:製品 p の期間 t の需要量
    demands: list[list[float]] = Field(min_length=1)
    setup_costs: list[float]
    setup_times: list[float]
    holding_costs: list[float]
    # capacities[t]:期間 t に使える時間
    capacities: list[float]

    @model_validator(mode="after")
    def _shapes(self) -> LotSizingInput:
        n_p, n_t = self.num_products, self.num_periods
        if any(len(row) != n_t for row in self.demands):
            raise ValueError("demands の各行の長さは期間の数にする")
        for name in ("setup_costs", "setup_times", "holding_costs"):
            if len(getattr(self, name)) != n_p:
                raise ValueError(f"{name} の長さは製品の数にする")
        if len(self.capacities) != n_t:
            raise ValueError("capacities の長さは期間の数にする")
        return self

    @property
    def num_products(self) -> int:
        return len(self.demands)

    @property
    def num_periods(self) -> int:
        return len(self.demands[0])

    def remaining_demand(self, p: int, t: int) -> float:
        """製品 p の期間 t 以降の需要量の合計 Σ_{τ>=t} d_pτ。"""
        return sum(self.demands[p][t:])

    def setup_limit(self, p: int, t: int) -> float:
        """段取りしたときに作れる量の上限 M_pt = min(C_t − st_p, Σ_{τ>=t} d_pτ)(強い M)。"""
        return max(0.0, min(self.capacities[t] - self.setup_times[p], self.remaining_demand(p, t)))


class LotSizingOutput(BaseModel):
    # production[p][t]・inventory[p][t]:製品 p の期間 t の生産量・期末在庫
    production: list[list[float]]
    inventory: list[list[float]]
    # setups[p][t]:製品 p を期間 t に段取りするなら True
    setups: list[list[bool]]
