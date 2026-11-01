"""施設配置問題の流量型の定式化(HiGHS)。変数と制約は flow_pulp.py と同じ。

数式は docs/problems/facility_location.md の「定式化」。関連:modelers/highspy_optimizer.py。
"""

from __future__ import annotations

import highspy

from wingbe.optimization.common.modelers.highspy_optimizer import HighspyOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.facility_location.dtos import (
    FacilityLocationInput,
    FacilityLocationOutput,
)

_INTEGER = highspy.HighsVarType.kInteger


class FlowHighspy(HighspyOptimizer[FacilityLocationInput, FacilityLocationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 施設の添字 i = 0..num_facilities-1、顧客の添字 j = 0..num_customers-1
        self.facilities = range(d.num_facilities)
        self.customers = range(d.num_customers)
        # y[i] ∈ {0, 1}:施設 i を開くなら 1
        self.y = [m.addVariable(lb=0, ub=1, type=_INTEGER, name=f"y_{i}") for i in self.facilities]
        # x[i, j] ∈ [0, min(u_i, d_j)]:施設 i から顧客 j への輸送量(連続)
        self.x = {
            (i, j): m.addVariable(lb=0, ub=d.route_limit(i, j), name=f"x_{i}_{j}")
            for i in self.facilities
            for j in self.customers
        }

    # ===== 制約 =====

    def _add_demand_constraint(self) -> None:
        """顧客に届く量の合計は需要量以上:Σ_i x[i,j] >= d_j。"""
        for j in self.customers:
            received = self.model.qsum(self.x[i, j] for i in self.facilities)
            self.model.addConstr(received >= self.data.demands[j])

    def _add_capacity_constraint(self) -> None:
        """開いた施設だけが、容量まで出せる:Σ_j x[i,j] <= u_i y[i]。"""
        for i in self.facilities:
            shipped = self.model.qsum(self.x[i, j] for j in self.customers)
            self.model.addConstr(shipped <= self.data.capacities[i] * self.y[i])

    def _add_strong_linking_constraint(self) -> None:
        """経路ごとの結び付け:x[i,j] <= min(u_i, d_j) y[i](LP 緩和を強める、省いても解は同じ)。"""
        for (i, j), x in self.x.items():
            self.model.addConstr(x <= self.data.route_limit(i, j) * self.y[i])

    # ===== 目的項 =====

    def _add_fixed_cost_objective(self) -> Expr:
        """開設費の合計 Σ_i f_i y[i]。"""
        return self.model.qsum(f * y for f, y in zip(self.data.fixed_costs, self.y, strict=True))

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j]。"""
        costs = self.data.costs
        return self.model.qsum(costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> FacilityLocationOutput:
        value = self.model.val
        return FacilityLocationOutput(
            open_facilities=[value(y) > 0.5 for y in self.y],
            shipments=[[value(self.x[i, j]) for j in self.customers] for i in self.facilities],
        )
