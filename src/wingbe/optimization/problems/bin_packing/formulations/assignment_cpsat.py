"""箱詰め問題の割り当て型の定式化(CP-SAT)。変数と制約は assignment_pulp.py と同じ(全て整数)。

数式は docs/problems/bin_packing.md の「定式化」。関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class AssignmentCpsat(CpsatOptimizer[BinPackingInput, BinPackingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 品物の添字 i = 0..num_items-1、箱の添字 b = 0..max_bins-1
        self.items = range(d.num_items)
        self.bins = range(d.max_bins)
        # x[i, b] ∈ {0, 1}:品物 i を箱 b に入れるなら 1
        self.x: dict[tuple[int, int], cp_model.IntVar] = {
            (i, b): m.new_bool_var(f"x_{i}_{b}") for i in self.items for b in self.bins
        }
        # y[b] ∈ {0, 1}:箱 b を使うなら 1
        self.y: list[cp_model.IntVar] = [m.new_bool_var(f"y_{b}") for b in self.bins]

    def _add_model_structure(self) -> None:
        """y[b] を「箱 b を使う」の意味に保ち、同じ解の並べ替え(箱の番号の入れ替え)を除く。"""
        m = self.model
        for b in self.bins:
            # 品物を入れた箱は使う:x[i,b] <= y[b]
            for i in self.items:
                m.add(self.x[i, b] <= self.y[b])
            # 空の箱は使わない:y[b] <= Σ_i x[i,b]
            m.add(self.y[b] <= sum(self.x[i, b] for i in self.items))
            # 使う箱は番号の小さい順に詰める:y[b] >= y[b+1]
            if b + 1 < self.data.max_bins:
                m.add(self.y[b] >= self.y[b + 1])

    def _load(self, b: int) -> Expr:
        """箱 b の積載量 Σ_i s_i x[i,b]。"""
        return sum(self.data.sizes[i] * self.x[i, b] for i in self.items)

    # ===== 制約 =====

    def _add_item_is_assigned_constraint(self) -> None:
        """どの品物も、ちょうど 1 つの箱に入れる(CP-SAT の add_exactly_one)。"""
        for i in self.items:
            self.model.add_exactly_one(self.x[i, b] for b in self.bins)

    def _add_capacity_constraint(self) -> None:
        """使う箱の積載量は容量以下:Σ_i s_i x[i,b] <= C y[b]。"""
        for b in self.bins:
            self.model.add(self._load(b) <= self.data.capacity * self.y[b])

    # ===== 目的項 =====

    def _add_num_bins_objective(self) -> Expr:
        """使った箱の数 Σ_b y[b]。"""
        return sum(self.y)

    def _add_max_load_objective(self) -> Expr:
        """最も重い箱の積載量 L(L >= 各箱の積載量)。"""
        # L ∈ [0, C]:最も重い箱の積載量(この目的項を使うときだけ作る)
        max_load = self.model.new_int_var(0, self.data.capacity, "max_load")
        for b in self.bins:
            self.model.add(max_load >= self._load(b))
        return max_load

    # ===== 解の取り出し =====

    def _extract_output(self) -> BinPackingOutput:
        def bin_of(i: int) -> int:
            return next((b for b in self.bins if self.solver.boolean_value(self.x[i, b])), -1)

        return BinPackingOutput(bin_of_item=[bin_of(i) for i in self.items])
