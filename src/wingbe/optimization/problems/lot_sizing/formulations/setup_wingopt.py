"""ロットサイジングの段取り型の定式化(wingopt)。変数と制約は setup_pulp.py と同じ。

式は配列の演算子(@・要素ごとの積)で数式とほぼ同じ形に書く。容量は行列の不等式 1 本、段取りは
要素ごとの不等式 x <= M ∘ y を 1 本で足す。0-1 変数を使うので wingopt.lp では UNSUPPORTED になる
(それも結果として残す)。数式は docs/problems/lot_sizing.md の「定式化」。
関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.lot_sizing.dtos import LotSizingInput, LotSizingOutput


class SetupWingopt(WingoptOptimizer[LotSizingInput, LotSizingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 製品の数 np_(添字 p)、期間の数 nt(添字 t)
        self.np_, self.nt = d.num_products, d.num_periods
        shape = (self.np_, self.nt)
        # 上限は行優先([p, t] が p * nt + t 番目)に並べて渡す
        cells = [(p, t) for p in range(self.np_) for t in range(self.nt)]
        # x[p, t] ∈ [0, C_t]:製品 p を期間 t に作る量(連続。形 (np_, nt))
        self.x = m.add_vars("x", shape, ub=[d.capacities[t] for _, t in cells])
        # I[p, t] ∈ [0, Σ_{τ>t} d_pτ]:製品 p の期間 t の期末在庫(連続。残りの需要より多くは持たない)
        self.inv = m.add_vars("I", shape, ub=[d.remaining_demand(p, t + 1) for p, t in cells])
        # y[p, t] ∈ {0, 1}:製品 p を期間 t に段取りするなら 1(形 (np_, nt))
        self.y = m.add_vars("y", shape, kind="binary", ub=1)

    # ===== 制約 =====

    def _add_balance_constraint(self) -> None:
        """在庫の釣り合い:I[:,t−1] + x[:,t] − I[:,t] = d[:,t](期間ごとの等式。I[:,−1] = 0)。"""
        demands = self.data.demands
        for t in range(self.nt):
            flow = self.x[:, t] - self.inv[:, t]
            if t > 0:
                flow = flow + self.inv[:, t - 1]
            self.model.add_constraint(
                flow == [demands[p][t] for p in range(self.np_)], group="balance"
            )

    def _add_capacity_constraint(self) -> None:
        """期間ごとの容量:1^T x + st^T y <= C(形 (1, nt))。"""
        ones = [[1.0] * self.np_]
        used = ones @ self.x + [self.data.setup_times] @ self.y
        self.model.add_constraint(used <= [self.data.capacities], group="capacity")

    def _add_setup_constraint(self) -> None:
        """段取りした期間だけ作れる(強い M):x <= M ∘ y、M_pt = min(C_t − st_p, 残りの需要)。"""
        limits = [[self.data.setup_limit(p, t) for t in range(self.nt)] for p in range(self.np_)]
        self.model.add_constraint(self.x - self.y * limits <= 0, group="setup")

    def _add_setup_big_m_constraint(self) -> None:
        """段取りした期間だけ作れる(弱い大きな M):x <= C ∘ y(C_t を製品の数だけ並べた行列)。"""
        limits = [self.data.capacities] * self.np_
        self.model.add_constraint(self.x - self.y * limits <= 0, group="setup_big_m")

    # ===== 目的項 =====

    def _add_setup_cost_objective(self) -> Expr:
        """段取りの費用 Σ_pt s_p y[p,t](s を列ベクトルにして要素ごとに掛ける)。"""
        return (self.y * self._per_product(self.data.setup_costs)).sum()

    def _add_holding_cost_objective(self) -> Expr:
        """在庫の費用 Σ_pt h_p I[p,t]。"""
        return (self.inv * self._per_product(self.data.holding_costs)).sum()

    def _per_product(self, values: list[float]) -> list[list[float]]:
        """製品ごとの値を、(製品, 期間) の行列に広げる。"""
        return [[v] * self.nt for v in values]

    # ===== 解の取り出し =====

    def _extract_output(self) -> LotSizingOutput:
        def table(values: list[float]) -> list[list[float]]:
            # 値は行優先:[p, t] は p * nt + t 番目
            return [values[p * self.nt : (p + 1) * self.nt] for p in range(self.np_)]

        return LotSizingOutput(
            production=table(self.evaluate_array(self.x)),
            inventory=table(self.evaluate_array(self.inv)),
            setups=[[v > 0.5 for v in row] for row in table(self.evaluate_array(self.y))],
        )
