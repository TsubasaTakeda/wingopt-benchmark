"""集合被覆問題の 0-1 型の定式化(PySCIPOpt)。変数と制約は binary_pulp.py と同じ。

数式は docs/problems/set_cover.md の「定式化」。関連:modelers/pyscipopt_optimizer.py。
"""

from __future__ import annotations

from pyscipopt import Variable, quicksum

from wingbe.optimization.common.modelers.pyscipopt_optimizer import PyscipoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.set_cover.dtos import SetCoverInput, SetCoverOutput


class BinaryPyscipopt(PyscipoptOptimizer[SetCoverInput, SetCoverOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # 集合の添字 s = 0..num_sets-1(要素の添字は e = 0..num_elements-1)
        self.sets = range(self.data.num_sets)
        # x[s] ∈ {0, 1}:集合 s を選ぶなら 1
        self.x: list[Variable] = [self.model.addVar(f"x_{s}", vtype="B") for s in self.sets]

    # ===== 制約 =====

    def _add_cover_constraint(self) -> None:
        """どの要素も、選んだ集合のどれかに含まれる:Σ_{s ∋ e} x[s] >= 1。"""
        for e, covering in enumerate(self.data.sets_covering):
            self.model.addCons(quicksum(self.x[s] for s in covering) >= 1, name=f"cover_{e}")

    # ===== 目的項 =====

    def _add_set_cost_objective(self) -> Expr:
        """選んだ集合の費用の合計 Σ_s c_s x[s]。"""
        return quicksum(c * x for c, x in zip(self.data.costs, self.x, strict=True))

    # ===== 解の取り出し =====

    def _extract_output(self) -> SetCoverOutput:
        return SetCoverOutput(chosen=[self.model.getVal(x) > 0.5 for x in self.x])
