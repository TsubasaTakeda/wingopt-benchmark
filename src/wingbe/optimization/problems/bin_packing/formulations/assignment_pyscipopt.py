"""箱詰め問題の割り当て型の定式化(PySCIPOpt)。変数と制約は assignment_pulp.py と同じ。

数式は docs/problems/bin_packing.md の「定式化」。関連:modelers/pyscipopt_optimizer.py。
"""

from __future__ import annotations

from pyscipopt import Variable, quicksum

from wingbe.optimization.common.modelers.pyscipopt_optimizer import PyscipoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class AssignmentPyscipopt(PyscipoptOptimizer[BinPackingInput, BinPackingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 品物の添字 i = 0..num_items-1、箱の添字 b = 0..max_bins-1
        self.items = range(d.num_items)
        self.bins = range(d.max_bins)
        # x[i, b] ∈ {0, 1}:品物 i を箱 b に入れるなら 1
        self.x: dict[tuple[int, int], Variable] = {
            (i, b): m.addVar(f"x_{i}_{b}", vtype="B") for i in self.items for b in self.bins
        }
        # y[b] ∈ {0, 1}:箱 b を使うなら 1
        self.y: list[Variable] = [m.addVar(f"y_{b}", vtype="B") for b in self.bins]

    def _add_model_structure(self) -> None:
        """y[b] を「箱 b を使う」の意味に保ち、同じ解の並べ替え(箱の番号の入れ替え)を除く。"""
        m = self.model
        for b in self.bins:
            # 品物を入れた箱は使う:x[i,b] <= y[b]
            for i in self.items:
                m.addCons(self.x[i, b] <= self.y[b], name=f"link_{i}_{b}")
            # 空の箱は使わない:y[b] <= Σ_i x[i,b]
            m.addCons(self.y[b] <= quicksum(self.x[i, b] for i in self.items), name=f"used_{b}")
            # 使う箱は番号の小さい順に詰める:y[b] >= y[b+1]
            if b + 1 < self.data.max_bins:
                m.addCons(self.y[b] >= self.y[b + 1], name=f"symmetry_{b}")

    def _load(self, b: int) -> Expr:
        """箱 b の積載量 Σ_i s_i x[i,b]。"""
        return quicksum(self.data.sizes[i] * self.x[i, b] for i in self.items)

    # ===== 制約 =====

    def _add_item_is_assigned_constraint(self) -> None:
        """どの品物も、ちょうど 1 つの箱に入れる:Σ_b x[i,b] = 1。"""
        for i in self.items:
            self.model.addCons(quicksum(self.x[i, b] for b in self.bins) == 1, name=f"assign_{i}")

    def _add_capacity_constraint(self) -> None:
        """使う箱の積載量は容量以下:Σ_i s_i x[i,b] <= C y[b]。"""
        for b in self.bins:
            self.model.addCons(
                self._load(b) <= self.data.capacity * self.y[b], name=f"capacity_{b}"
            )

    # ===== 目的項 =====

    def _add_num_bins_objective(self) -> Expr:
        """使った箱の数 Σ_b y[b]。"""
        return quicksum(self.y)

    def _add_max_load_objective(self) -> Expr:
        """最も重い箱の積載量 L(L >= 各箱の積載量)。"""
        # L >= 0:最も重い箱の積載量(この目的項を使うときだけ作る)
        max_load = self.model.addVar("max_load", lb=0)
        for b in self.bins:
            self.model.addCons(max_load >= self._load(b), name=f"max_load_{b}")
        return quicksum([max_load])

    # ===== 解の取り出し =====

    def _extract_output(self) -> BinPackingOutput:
        def bin_of(i: int) -> int:
            return next((b for b in self.bins if self.model.getVal(self.x[i, b]) > 0.5), -1)

        return BinPackingOutput(bin_of_item=[bin_of(i) for i in self.items])
