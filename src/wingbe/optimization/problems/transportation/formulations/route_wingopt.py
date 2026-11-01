"""輸送問題の経路型の定式化(wingopt)。変数と制約は route_pulp.py と同じ。

式は配列の演算子(@・要素ごとの積)で数式とほぼ同じ形に書く。LP なので wingopt.lp・wingopt.mip の
どちらでも解ける。数式は docs/problems/transportation.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.transportation.dtos import (
    TransportationInput,
    TransportationOutput,
)


class RouteWingopt(WingoptOptimizer[TransportationInput, TransportationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 工場の数 m(添字 i)、店の数 n(添字 j)
        self.m, self.n = d.num_sources, d.num_sinks
        # x[i, j] >= 0:工場 i から店 j への輸送量(連続。形 (m, n) の配列)
        self.x = self.model.add_vars("x", (self.m, self.n))

    # ===== 制約 =====

    def _add_supply_constraint(self) -> None:
        """工場から出す量の合計は供給量以下:x 1 <= s(行ごとの和。形 (m, 1))。"""
        ones = [[1.0]] * self.n
        supplies = [[s] for s in self.data.supplies]
        self.model.add_constraint(self.x @ ones <= supplies, group="supply")

    def _add_demand_constraint(self) -> None:
        """店に届く量の合計は需要量以上:1^T x >= d(列ごとの和。形 (1, n))。"""
        ones = [[1.0] * self.m]
        self.model.add_constraint(ones @ self.x >= [self.data.demands], group="demand")

    # ===== 目的項 =====

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j](要素ごとの積の総和)。"""
        return (self.x * self.data.costs).sum()

    # ===== 解の取り出し =====

    def _extract_output(self) -> TransportationOutput:
        # x の値(行優先:x[i, j] は i * n + j 番目)
        x = self.evaluate_array(self.x)
        return TransportationOutput(
            shipments=[x[i * self.n : (i + 1) * self.n] for i in range(self.m)]
        )
