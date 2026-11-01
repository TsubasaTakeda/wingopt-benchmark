"""箱詰め問題の割り当て型の定式化(CP-SAT)。変数と制約は assignment_pulp.py と同じ(全て整数)。

数式は docs/problems/bin_packing.md の「定式化」。関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class AssignmentCpsat(CpsatOptimizer[BinPackingInput, BinPackingOutput]):
    def _add_variables(self) -> None:
        d, m = self.data, self.model
        self.items, self.bins = range(d.num_items), range(d.max_bins)
        self.x = {(i, b): m.new_bool_var(f"x_{i}_{b}") for i in self.items for b in self.bins}
        self.y = [m.new_bool_var(f"y_{b}") for b in self.bins]
        for b in self.bins:
            for i in self.items:
                m.add(self.x[i, b] <= self.y[b])
            m.add(self.y[b] <= sum(self.x[i, b] for i in self.items))
            if b + 1 < d.max_bins:
                m.add(self.y[b] >= self.y[b + 1])

    def _load(self, b: int) -> Expr:
        return sum(self.data.sizes[i] * self.x[i, b] for i in self.items)

    def _constraints(self) -> Mapping[str, Callable[[], None]]:
        return {"item_is_assigned": self._item_is_assigned, "capacity": self._capacity}

    def _item_is_assigned(self) -> None:
        for i in self.items:
            self.model.add_exactly_one(self.x[i, b] for b in self.bins)

    def _capacity(self) -> None:
        for b in self.bins:
            self.model.add(self._load(b) <= self.data.capacity * self.y[b])

    def _objective_terms(self) -> Mapping[str, Callable[[], Expr]]:
        return {"num_bins": self._num_bins, "max_load": self._max_load}

    def _num_bins(self) -> Expr:
        return sum(self.y)

    def _max_load(self) -> Expr:
        top = self.model.new_int_var(0, self.data.capacity, "max_load")
        for b in self.bins:
            self.model.add(top >= self._load(b))
        return top

    def _extract(self) -> BinPackingOutput:
        def bin_of(i: int) -> int:
            return next((b for b in self.bins if self.solver.boolean_value(self.x[i, b])), -1)

        return BinPackingOutput(bin_of_item=[bin_of(i) for i in self.items])
