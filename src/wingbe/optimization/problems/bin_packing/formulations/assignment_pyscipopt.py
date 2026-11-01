"""箱詰め問題の割り当て型の定式化(PySCIPOpt)。変数と制約は assignment_pulp.py と同じ。

数式は docs/problems/bin_packing.md の「定式化」。関連:modelers/pyscipopt_optimizer.py。
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from pyscipopt import quicksum

from wingbe.optimization.common.modelers.pyscipopt_optimizer import PyscipoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class AssignmentPyscipopt(PyscipoptOptimizer[BinPackingInput, BinPackingOutput]):
    def _add_variables(self) -> None:
        d, m = self.data, self.model
        self.items, self.bins = range(d.num_items), range(d.max_bins)
        self.x = {(i, b): m.addVar(f"x_{i}_{b}", vtype="B") for i in self.items for b in self.bins}
        self.y = [m.addVar(f"y_{b}", vtype="B") for b in self.bins]
        for b in self.bins:
            for i in self.items:
                m.addCons(self.x[i, b] <= self.y[b], name=f"link_{i}_{b}")
            m.addCons(self.y[b] <= quicksum(self.x[i, b] for i in self.items), name=f"used_{b}")
            if b + 1 < d.max_bins:
                m.addCons(self.y[b] >= self.y[b + 1], name=f"symmetry_{b}")

    def _load(self, b: int) -> Expr:
        return quicksum(self.data.sizes[i] * self.x[i, b] for i in self.items)

    def _constraints(self) -> Mapping[str, Callable[[], None]]:
        return {"item_is_assigned": self._item_is_assigned, "capacity": self._capacity}

    def _item_is_assigned(self) -> None:
        for i in self.items:
            self.model.addCons(quicksum(self.x[i, b] for b in self.bins) == 1, name=f"assign_{i}")

    def _capacity(self) -> None:
        for b in self.bins:
            self.model.addCons(
                self._load(b) <= self.data.capacity * self.y[b], name=f"capacity_{b}"
            )

    def _objective_terms(self) -> Mapping[str, Callable[[], Expr]]:
        return {"num_bins": self._num_bins, "max_load": self._max_load}

    def _num_bins(self) -> Expr:
        return quicksum(self.y)

    def _max_load(self) -> Expr:
        top = self.model.addVar("max_load", lb=0)
        for b in self.bins:
            self.model.addCons(top >= self._load(b), name=f"max_load_{b}")
        return quicksum([top])

    def _extract(self) -> BinPackingOutput:
        def bin_of(i: int) -> int:
            return next((b for b in self.bins if self.model.getVal(self.x[i, b]) > 0.5), -1)

        return BinPackingOutput(bin_of_item=[bin_of(i) for i in self.items])
