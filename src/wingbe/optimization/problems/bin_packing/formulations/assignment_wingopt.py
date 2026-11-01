"""箱詰め問題の割り当て型の定式化(wingopt)。変数と制約は assignment_pulp.py と同じ。

式は配列の演算子(@・連鎖比較)で数式とほぼ同じ形に書く。0-1 変数を使うので wingopt.mip だけで解く。
数式は docs/problems/bin_packing.md の「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class AssignmentWingopt(WingoptOptimizer[BinPackingInput, BinPackingOutput]):
    def _add_variables(self) -> None:
        d, m = self.data, self.model
        n, nb = d.num_items, d.max_bins
        # x[i,b]:品物 i を箱 b に入れる、y[b]:箱 b を使う
        self.x = m.add_vars("x", (n, nb), kind="binary", ub=1)
        self.y = m.add_vars("y", nb, kind="binary", ub=1)
        for b in range(nb):
            for i in range(n):
                m.add_constraint(self.x[i, b] <= self.y[b], group="link")
            m.add_constraint(self.y[b] <= self.x[:, b].sum(), group="used")
            if b + 1 < nb:
                m.add_constraint(self.y[b] >= self.y[b + 1], group="symmetry")

    def _loads(self) -> Expr:
        """箱ごとの積載量 Σ_i s_i x[i,b](長さ max_bins の配列)。"""
        return [self.data.sizes] @ self.x

    def _constraints(self) -> Mapping[str, Callable[[], None]]:
        return {"item_is_assigned": self._item_is_assigned, "capacity": self._capacity}

    def _item_is_assigned(self) -> None:
        ones = [[1.0]] * self.data.max_bins
        self.model.add_constraint(self.x @ ones == 1, group="item_is_assigned")

    def _capacity(self) -> None:
        loads = self._loads()
        for b in range(self.data.max_bins):
            self.model.add_constraint(
                loads[0, b] <= self.data.capacity * self.y[b], group="capacity"
            )

    def _objective_terms(self) -> Mapping[str, Callable[[], Expr]]:
        return {"num_bins": self._num_bins, "max_load": self._max_load}

    def _num_bins(self) -> Expr:
        return self.y.sum()

    def _max_load(self) -> Expr:
        top = self.model.add_var("max_load")
        loads = self._loads()
        for b in range(self.data.max_bins):
            self.model.add_constraint(top >= loads[0, b], group="max_load")
        return top

    def _extract(self) -> BinPackingOutput:
        n, nb = self.data.num_items, self.data.max_bins
        x = self.evaluate_array(self.x)

        def bin_of(i: int) -> int:
            return next((b for b in range(nb) if x[i * nb + b] > 0.5), -1)

        return BinPackingOutput(bin_of_item=[bin_of(i) for i in range(n)])
