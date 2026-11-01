"""生産計画の在庫型の定式化(wingopt)。変数と制約は inventory_pulp.py と同じ。

式は配列の演算子(@・要素ごとの積)で数式とほぼ同じ形に書く。資源の容量は行列の不等式 A x <= C を
1 つで足す。数式は docs/problems/production_planning.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.production_planning.dtos import (
    ProductionInput,
    ProductionOutput,
)


class InventoryWingopt(WingoptOptimizer[ProductionInput, ProductionOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 製品の数 np_(添字 p)、期間の数 nt(添字 t)
        self.np_, self.nt = d.num_products, d.num_periods
        shape = (self.np_, self.nt)
        # x[p, t] >= 0:製品 p を期間 t に作る量(連続。形 (np_, nt))
        self.x = m.add_vars("x", shape)
        # s[p, t] >= 0:製品 p の期間 t の期末在庫(連続。形 (np_, nt))
        self.s = m.add_vars("s", shape)
        # u[p, t] >= 0:製品 p の期間 t の欠品量(連続。形 (np_, nt))
        self.u = m.add_vars("u", shape)

    # ===== 制約 =====

    def _add_balance_constraint(self) -> None:
        """在庫の釣り合い:s[:,t−1] + x[:,t] + u[:,t] − s[:,t] = d[:,t](期間ごとの等式)。"""
        demands = self.data.demands
        for t in range(self.nt):
            flow = self.x[:, t] + self.u[:, t] - self.s[:, t]
            if t > 0:
                flow = flow + self.s[:, t - 1]
            self.model.add_constraint(
                flow == [demands[p][t] for p in range(self.np_)], group="balance"
            )

    def _add_capacity_constraint(self) -> None:
        """資源の容量:A x <= C(A は (資源, 製品)、C は (資源, 期間) の行列)。"""
        self.model.add_constraint(
            self.data.usage @ self.x <= self.data.capacities, group="capacity"
        )

    # ===== 目的項 =====

    def _add_production_cost_objective(self) -> Expr:
        """生産費 Σ_pt c_p x[p,t](c を列ベクトルにして要素ごとに掛ける)。"""
        return (self.x * self._per_product(self.data.production_costs)).sum()

    def _add_holding_cost_objective(self) -> Expr:
        """在庫費 Σ_pt h_p s[p,t]。"""
        return (self.s * self._per_product(self.data.holding_costs)).sum()

    def _add_shortage_cost_objective(self) -> Expr:
        """欠品費 Σ_pt b_p u[p,t]。"""
        return (self.u * self._per_product(self.data.shortage_costs)).sum()

    def _per_product(self, values: list[float]) -> list[list[float]]:
        """製品ごとの値を、(製品, 期間) の行列に広げる。"""
        return [[v] * self.nt for v in values]

    # ===== 解の取り出し =====

    def _extract_output(self) -> ProductionOutput:
        def table(values: list[float]) -> list[list[float]]:
            # 値は行優先:[p, t] は p * nt + t 番目
            return [values[p * self.nt : (p + 1) * self.nt] for p in range(self.np_)]

        return ProductionOutput(
            production=table(self.evaluate_array(self.x)),
            inventory=table(self.evaluate_array(self.s)),
            shortage=table(self.evaluate_array(self.u)),
        )
