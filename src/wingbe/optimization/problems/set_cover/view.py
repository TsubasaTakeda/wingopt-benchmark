"""集合被覆問題の見せ方。指標(費用の合計・選んだ数・要素が平均何重に覆われるか)と、選んだ集合ごとに
覆う要素を並べた区間(横軸は要素の番号)。関連:common/output_view_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.set_cover.dtos import SetCoverInput, SetCoverOutput


class SetCoverView(OutputViewBase[SetCoverInput, SetCoverOutput]):
    def size(self, data: SetCoverInput) -> dict[str, int]:
        return {"num_elements": data.num_elements, "num_sets": data.num_sets}

    def metrics(self, data: SetCoverInput, output: SetCoverOutput) -> dict[str, float]:
        chosen = [s for s, flag in enumerate(output.chosen) if flag]
        return {
            "set_cost": sum(data.costs[s] for s in chosen),
            "num_chosen": float(len(chosen)),
            "mean_coverage": sum(len(data.sets[s]) for s in chosen) / data.num_elements,
        }

    def segments(self, data: SetCoverInput, output: SetCoverOutput) -> list[Segment]:
        """選んだ集合を行、覆う要素を幅 1 の棒にする(横軸は要素の番号)。"""
        return [
            Segment(lane=f"集合 {s}(費用 {data.costs[s]:g})", start=e, end=e + 1, label=f"{e}")
            for s, flag in enumerate(output.chosen)
            if flag
            for e in data.sets[s]
        ]
