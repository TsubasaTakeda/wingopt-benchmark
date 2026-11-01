"""箱詰め問題の割り当て型の定式化(PuLP)。x[i,b] = 品物 i を箱 b に入れる、y[b] = 箱 b を使う。

構造の制約(常に入れる):x[i,b] <= y[b]、y[b] <= Σ_i x[i,b](空の箱は使わない)、
y[b] >= y[b+1](対称性)。
数式は docs/problems/bin_packing.md の「定式化」。関連:modelers/pulp_optimizer.py。
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

import pulp

from wingbe.optimization.common.modelers.pulp_optimizer import PulpOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class AssignmentPulp(PulpOptimizer[BinPackingInput, BinPackingOutput]):
    def _add_variables(self) -> None:
        d = self.data
        self.items, self.bins = range(d.num_items), range(d.max_bins)
        self.x = {
            (i, b): self.prob.add_variable(f"x_{i}_{b}", cat="Binary")
            for i in self.items
            for b in self.bins
        }
        self.y = [self.prob.add_variable(f"y_{b}", cat="Binary") for b in self.bins]
        for b in self.bins:
            for i in self.items:
                self.prob += (self.x[i, b] <= self.y[b], f"link_{i}_{b}")
            self.prob += (self.y[b] <= pulp.lpSum(self.x[i, b] for i in self.items), f"used_{b}")
            if b + 1 < d.max_bins:
                self.prob += (self.y[b] >= self.y[b + 1], f"symmetry_{b}")

    def _load(self, b: int) -> Expr:
        return pulp.lpSum(self.data.sizes[i] * self.x[i, b] for i in self.items)

    def _constraints(self) -> Mapping[str, Callable[[], None]]:
        return {"item_is_assigned": self._item_is_assigned, "capacity": self._capacity}

    def _item_is_assigned(self) -> None:
        for i in self.items:
            self.prob += (pulp.lpSum(self.x[i, b] for b in self.bins) == 1, f"assign_{i}")

    def _capacity(self) -> None:
        for b in self.bins:
            self.prob += (self._load(b) <= self.data.capacity * self.y[b], f"capacity_{b}")

    def _objective_terms(self) -> Mapping[str, Callable[[], Expr]]:
        return {"num_bins": self._num_bins, "max_load": self._max_load}

    def _num_bins(self) -> Expr:
        return pulp.lpSum(self.y)

    def _max_load(self) -> Expr:
        top = self.prob.add_variable("max_load", lowBound=0)
        for b in self.bins:
            self.prob += (top >= self._load(b), f"max_load_{b}")
        return top + 0

    def _extract(self) -> BinPackingOutput:
        def bin_of(i: int) -> int:
            return next((b for b in self.bins if (self.x[i, b].value() or 0) > 0.5), -1)

        return BinPackingOutput(bin_of_item=[bin_of(i) for i in self.items])
