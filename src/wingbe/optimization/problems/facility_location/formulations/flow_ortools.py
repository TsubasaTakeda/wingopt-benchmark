"""施設配置問題の流量型の定式化(OR-Tools の pywraplp)。変数と制約は flow_pulp.py と同じ。

GLOP・PDLP・CLP は LP 専用なので、0-1 変数を使うこのモデルは UNSUPPORTED になる
(それも結果として残す)。
数式は docs/problems/facility_location.md の「定式化」。関連:modelers/ortools_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.ortools_optimizer import OrtoolsOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.facility_location.dtos import (
    FacilityLocationInput,
    FacilityLocationOutput,
)


class FlowOrtools(OrtoolsOptimizer[FacilityLocationInput, FacilityLocationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 施設の添字 i = 0..num_facilities-1、顧客の添字 j = 0..num_customers-1
        self.facilities = range(d.num_facilities)
        self.customers = range(d.num_customers)
        # y[i] ∈ {0, 1}:施設 i を開くなら 1
        self.y = [m.BoolVar(f"y_{i}") for i in self.facilities]
        # x[i, j] ∈ [0, min(u_i, d_j)]:施設 i から顧客 j への輸送量(連続)
        self.x = {
            (i, j): m.NumVar(0, d.route_limit(i, j), f"x_{i}_{j}")
            for i in self.facilities
            for j in self.customers
        }

    # ===== 制約 =====

    def _add_demand_constraint(self) -> None:
        """顧客に届く量の合計は需要量以上:Σ_i x[i,j] >= d_j。"""
        for j in self.customers:
            received = self.model.Sum([self.x[i, j] for i in self.facilities])
            self.model.Add(received >= self.data.demands[j], f"demand_{j}")

    def _add_capacity_constraint(self) -> None:
        """開いた施設だけが、容量まで出せる:Σ_j x[i,j] <= u_i y[i]。"""
        for i in self.facilities:
            shipped = self.model.Sum([self.x[i, j] for j in self.customers])
            self.model.Add(shipped <= self.data.capacities[i] * self.y[i], f"capacity_{i}")

    def _add_strong_linking_constraint(self) -> None:
        """経路ごとの結び付け:x[i,j] <= min(u_i, d_j) y[i](LP 緩和を強める、省いても解は同じ)。"""
        for (i, j), x in self.x.items():
            self.model.Add(x <= self.data.route_limit(i, j) * self.y[i], f"link_{i}_{j}")

    # ===== 目的項 =====

    def _add_fixed_cost_objective(self) -> Expr:
        """開設費の合計 Σ_i f_i y[i]。"""
        fixed = self.data.fixed_costs
        return self.model.Sum([f * y for f, y in zip(fixed, self.y, strict=True)])

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j]。"""
        costs = self.data.costs
        return self.model.Sum([costs[i][j] * x for (i, j), x in self.x.items()])

    # ===== 解の取り出し =====

    def _extract_output(self) -> FacilityLocationOutput:
        return FacilityLocationOutput(
            open_facilities=[y.solution_value() > 0.5 for y in self.y],
            shipments=[
                [self.x[i, j].solution_value() for j in self.customers] for i in self.facilities
            ],
        )
