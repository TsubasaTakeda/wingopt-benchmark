"""箱詰め問題の割り当て型の定式化(wingopt)。変数と制約は assignment_pulp.py と同じ。

式は配列の演算子(@・連鎖比較)で数式とほぼ同じ形に書く。0-1 変数を使うので wingopt.mip だけで解く。
数式は docs/problems/bin_packing.md の「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class AssignmentWingopt(WingoptOptimizer[BinPackingInput, BinPackingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 品物の数 n(添字 i)、箱の数 nb(添字 b)
        self.n, self.nb = d.num_items, d.max_bins
        # x[i, b] ∈ {0, 1}:品物 i を箱 b に入れるなら 1(形 (n, nb) の配列)
        self.x = m.add_vars("x", (self.n, self.nb), kind="binary", ub=1)
        # y[b] ∈ {0, 1}:箱 b を使うなら 1(長さ nb の配列)
        self.y = m.add_vars("y", self.nb, kind="binary", ub=1)

    def _add_model_structure(self) -> None:
        """y[b] を「箱 b を使う」の意味に保ち、同じ解の並べ替え(箱の番号の入れ替え)を除く。"""
        m = self.model
        for b in range(self.nb):
            # 品物を入れた箱は使う:x[i,b] <= y[b]
            for i in range(self.n):
                m.add_constraint(self.x[i, b] <= self.y[b], group="link")
            # 空の箱は使わない:y[b] <= Σ_i x[i,b]
            m.add_constraint(self.y[b] <= self.x[:, b].sum(), group="used")
            # 使う箱は番号の小さい順に詰める:y[b] >= y[b+1]
            if b + 1 < self.nb:
                m.add_constraint(self.y[b] >= self.y[b + 1], group="symmetry")

    def _loads(self) -> Expr:
        """箱ごとの積載量 s^T x(形 (1, nb)。要素 [0, b] が箱 b の Σ_i s_i x[i,b])。"""
        return [self.data.sizes] @ self.x

    # ===== 制約 =====

    def _add_item_is_assigned_constraint(self) -> None:
        """どの品物も、ちょうど 1 つの箱に入れる:x 1 = 1(行ごとの和が 1)。"""
        ones = [[1.0]] * self.nb
        self.model.add_constraint(self.x @ ones == 1, group="item_is_assigned")

    def _add_capacity_constraint(self) -> None:
        """使う箱の積載量は容量以下:Σ_i s_i x[i,b] <= C y[b]。"""
        loads = self._loads()
        for b in range(self.nb):
            self.model.add_constraint(
                loads[0, b] <= self.data.capacity * self.y[b], group="capacity"
            )

    # ===== 目的項 =====

    def _add_num_bins_objective(self) -> Expr:
        """使った箱の数 Σ_b y[b]。"""
        return self.y.sum()

    def _add_max_load_objective(self) -> Expr:
        """最も重い箱の積載量 L(L >= 各箱の積載量)。"""
        # L >= 0:最も重い箱の積載量(この目的項を使うときだけ作る)
        max_load = self.model.add_var("max_load")
        loads = self._loads()
        for b in range(self.nb):
            self.model.add_constraint(max_load >= loads[0, b], group="max_load")
        return max_load

    # ===== 解の取り出し =====

    def _extract_output(self) -> BinPackingOutput:
        # x の値(行優先:x[i, b] は i * nb + b 番目)
        x = self.evaluate_array(self.x)

        def bin_of(i: int) -> int:
            return next((b for b in range(self.nb) if x[i * self.nb + b] > 0.5), -1)

        return BinPackingOutput(bin_of_item=[bin_of(i) for i in range(self.n)])
