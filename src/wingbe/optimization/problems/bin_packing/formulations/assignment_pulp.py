"""箱詰め問題の割り当て型の定式化(PuLP)。品物 i を箱 b に入れるかを 0-1 変数 x[i,b] で表す。

数式は docs/problems/bin_packing.md の「定式化」。関連:modelers/pulp_optimizer.py、
同じ定式化の他のモデラー版(assignment_pyscipopt.py・assignment_cpsat.py・assignment_wingopt.py)。
"""

from __future__ import annotations

import pulp

from wingbe.optimization.common.modelers.pulp_optimizer import PulpOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class AssignmentPulp(PulpOptimizer[BinPackingInput, BinPackingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 品物の添字 i = 0..num_items-1、箱の添字 b = 0..max_bins-1
        self.items = range(d.num_items)
        self.bins = range(d.max_bins)
        # x[i, b] ∈ {0, 1}:品物 i を箱 b に入れるなら 1
        self.x: dict[tuple[int, int], pulp.LpVariable] = {
            (i, b): self.prob.add_variable(f"x_{i}_{b}", cat="Binary")
            for i in self.items
            for b in self.bins
        }
        # y[b] ∈ {0, 1}:箱 b を使うなら 1
        self.y: list[pulp.LpVariable] = [
            self.prob.add_variable(f"y_{b}", cat="Binary") for b in self.bins
        ]

    def _add_model_structure(self) -> None:
        """y[b] を「箱 b を使う」の意味に保ち、同じ解の並べ替え(箱の番号の入れ替え)を除く。"""
        for b in self.bins:
            # 品物を入れた箱は使う:x[i,b] <= y[b]
            for i in self.items:
                self.prob += (self.x[i, b] <= self.y[b], f"link_{i}_{b}")
            # 空の箱は使わない:y[b] <= Σ_i x[i,b]
            self.prob += (self.y[b] <= pulp.lpSum(self.x[i, b] for i in self.items), f"used_{b}")
            # 使う箱は番号の小さい順に詰める:y[b] >= y[b+1]
            if b + 1 < self.data.max_bins:
                self.prob += (self.y[b] >= self.y[b + 1], f"symmetry_{b}")

    def _load(self, b: int) -> Expr:
        """箱 b の積載量 Σ_i s_i x[i,b]。"""
        return pulp.lpSum(self.data.sizes[i] * self.x[i, b] for i in self.items)

    # ===== 制約 =====

    def _add_item_is_assigned_constraint(self) -> None:
        """どの品物も、ちょうど 1 つの箱に入れる:Σ_b x[i,b] = 1。"""
        for i in self.items:
            self.prob += (pulp.lpSum(self.x[i, b] for b in self.bins) == 1, f"assign_{i}")

    def _add_capacity_constraint(self) -> None:
        """使う箱の積載量は容量以下:Σ_i s_i x[i,b] <= C y[b]。"""
        for b in self.bins:
            self.prob += (self._load(b) <= self.data.capacity * self.y[b], f"capacity_{b}")

    # ===== 目的項 =====

    def _add_num_bins_objective(self) -> Expr:
        """使った箱の数 Σ_b y[b]。"""
        return pulp.lpSum(self.y)

    def _add_max_load_objective(self) -> Expr:
        """最も重い箱の積載量 L(L >= 各箱の積載量)。"""
        # L >= 0:最も重い箱の積載量(この目的項を使うときだけ作る)
        max_load = self.prob.add_variable("max_load", lowBound=0)
        for b in self.bins:
            self.prob += (max_load >= self._load(b), f"max_load_{b}")
        return max_load + 0

    # ===== 解の取り出し =====

    def _extract_output(self) -> BinPackingOutput:
        def bin_of(i: int) -> int:
            return next((b for b in self.bins if (self.x[i, b].value() or 0) > 0.5), -1)

        return BinPackingOutput(bin_of_item=[bin_of(i) for i in self.items])
