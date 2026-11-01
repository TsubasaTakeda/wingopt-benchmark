"""施設配置問題の流量型の定式化(wingopt)。変数と制約は flow_pulp.py と同じ。

式は配列の演算子(@・要素ごとの積)で数式とほぼ同じ形に書く。0-1 変数を使うので wingopt.lp では
UNSUPPORTED になる(それも結果として残す)。数式は docs/problems/facility_location.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.facility_location.dtos import (
    FacilityLocationInput,
    FacilityLocationOutput,
)


class FlowWingopt(WingoptOptimizer[FacilityLocationInput, FacilityLocationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 施設の数 nf(添字 i)、顧客の数 nc(添字 j)
        self.nf, self.nc = d.num_facilities, d.num_customers
        # y[i] ∈ {0, 1}:施設 i を開くなら 1(長さ nf の配列)
        self.y = m.add_vars("y", self.nf, kind="binary", ub=1)
        # x[i, j] ∈ [0, min(u_i, d_j)]:施設 i から顧客 j への輸送量(連続。形 (nf, nc))
        # 上限は行優先(x[i, j] が i * nc + j 番目)に並べて渡す
        limits = [d.route_limit(i, j) for i in range(self.nf) for j in range(self.nc)]
        self.x = m.add_vars("x", (self.nf, self.nc), ub=limits)

    # ===== 制約 =====

    def _add_demand_constraint(self) -> None:
        """顧客に届く量の合計は需要量以上:1^T x >= d(列ごとの和。形 (1, nc))。"""
        ones = [[1.0] * self.nf]
        self.model.add_constraint(ones @ self.x >= [self.data.demands], group="demand")

    def _add_capacity_constraint(self) -> None:
        """開いた施設だけが、容量まで出せる:Σ_j x[i,j] <= u_i y[i]。"""
        for i in range(self.nf):
            capacity = self.data.capacities[i] * self.y[i]
            self.model.add_constraint(self.x[i, :].sum() <= capacity, group="capacity")

    def _add_strong_linking_constraint(self) -> None:
        """経路ごとの結び付け:x[i,j] <= min(u_i, d_j) y[i](LP 緩和を強める、省いても解は同じ)。"""
        for i in range(self.nf):
            for j in range(self.nc):
                limit = self.data.route_limit(i, j) * self.y[i]
                self.model.add_constraint(self.x[i, j] <= limit, group="strong_linking")

    # ===== 目的項 =====

    def _add_fixed_cost_objective(self) -> Expr:
        """開設費の合計 Σ_i f_i y[i](要素ごとの積の総和)。"""
        return (self.y * self.data.fixed_costs).sum()

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j](要素ごとの積の総和)。"""
        return (self.x * self.data.costs).sum()

    # ===== 解の取り出し =====

    def _extract_output(self) -> FacilityLocationOutput:
        # 値は行優先:x[i, j] は i * nc + j 番目
        y, x = self.evaluate_array(self.y), self.evaluate_array(self.x)
        return FacilityLocationOutput(
            open_facilities=[v > 0.5 for v in y],
            shipments=[x[i * self.nc : (i + 1) * self.nc] for i in range(self.nf)],
        )
