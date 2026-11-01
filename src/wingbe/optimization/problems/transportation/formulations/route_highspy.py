"""輸送問題の経路型の定式化(HiGHS)。変数と制約は route_pulp.py と同じ。

数式は docs/problems/transportation.md の「定式化」。関連:modelers/highspy_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.highspy_optimizer import HighspyOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.transportation.dtos import (
    TransportationInput,
    TransportationOutput,
)


class RouteHighspy(HighspyOptimizer[TransportationInput, TransportationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 工場の添字 i = 0..num_sources-1、店の添字 j = 0..num_sinks-1
        self.sources = range(d.num_sources)
        self.sinks = range(d.num_sinks)
        # x[i, j] >= 0:工場 i から店 j への輸送量(連続)
        self.x = {
            (i, j): self.model.addVariable(lb=0, name=f"x_{i}_{j}")
            for i in self.sources
            for j in self.sinks
        }

    # ===== 制約 =====

    def _add_supply_constraint(self) -> None:
        """工場から出す量の合計は供給量以下:Σ_j x[i,j] <= s_i。"""
        for i in self.sources:
            shipped = self.model.qsum(self.x[i, j] for j in self.sinks)
            self.model.addConstr(shipped <= self.data.supplies[i])

    def _add_demand_constraint(self) -> None:
        """店に届く量の合計は需要量以上:Σ_i x[i,j] >= d_j。"""
        for j in self.sinks:
            received = self.model.qsum(self.x[i, j] for i in self.sources)
            self.model.addConstr(received >= self.data.demands[j])

    # ===== 目的項 =====

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j]。"""
        costs = self.data.costs
        return self.model.qsum(costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> TransportationOutput:
        values = self.model.getSolution().col_value
        # 変数は (i, j) の行優先の順に足したので、列の番号は i * n + j
        n = self.data.num_sinks
        return TransportationOutput(
            shipments=[list(values[i * n : (i + 1) * n]) for i in self.sources]
        )
