"""集合被覆問題の検証。制約(全ての要素を覆う)を確かめ、目的項(選んだ集合の費用)を出力から求め直す。

名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.set_cover.dtos import SetCoverInput, SetCoverOutput

Data = SetCoverInput
Out = SetCoverOutput


class SetCoverValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_cover_constraint(self, data: Data, output: Out) -> list[str]:
        """どの要素も、選んだ集合のどれかに含まれる。"""
        if len(output.chosen) != data.num_sets:
            return ["chosen の長さが集合の数と違う"]
        return [
            f"要素 {e} を覆う集合を選んでいない"
            for e, covering in enumerate(data.sets_covering)
            if not any(output.chosen[s] for s in covering)
        ]

    # ===== 目的項 =====

    def _compute_set_cost_objective(self, data: Data, output: Out) -> float:
        """選んだ集合の費用の合計 Σ_s c_s x_s。"""
        return sum(c for c, chosen in zip(data.costs, output.chosen, strict=True) if chosen)
