"""集合被覆問題の 0-1 型の定式化(wingopt)。変数と制約は binary_pulp.py と同じ。

制約行列は疎(各要素を含む集合は 1〜2 割未満)なので、覆う制約は要素ごとに x[s] の和で書く。
0-1 変数を使うので wingopt.lp では UNSUPPORTED になる(それも結果として残す)。
数式は docs/problems/set_cover.md の「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.set_cover.dtos import SetCoverInput, SetCoverOutput


class BinaryWingopt(WingoptOptimizer[SetCoverInput, SetCoverOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        # x[s] ∈ {0, 1}:集合 s を選ぶなら 1(長さ num_sets の配列)
        self.x = self.model.add_vars("x", self.data.num_sets, kind="binary", ub=1)

    # ===== 制約 =====

    def _add_cover_constraint(self) -> None:
        """どの要素も、選んだ集合のどれかに含まれる:Σ_{s ∋ e} x[s] >= 1。"""
        for covering in self.data.sets_covering:
            covered = sum((self.x[s] for s in covering[1:]), self.x[covering[0]])
            self.model.add_constraint(covered >= 1, group="cover")

    # ===== 目的項 =====

    def _add_set_cost_objective(self) -> Expr:
        """選んだ集合の費用の合計 Σ_s c_s x[s](要素ごとの積の総和)。"""
        return (self.x * self.data.costs).sum()

    # ===== 解の取り出し =====

    def _extract_output(self) -> SetCoverOutput:
        return SetCoverOutput(chosen=[v > 0.5 for v in self.evaluate_array(self.x)])
