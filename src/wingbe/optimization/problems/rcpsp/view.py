"""RCPSP の見せ方。指標(makespan・最後の作業の実際の終了・時刻の上限 H との比)と、
作業のガントチャート。
関連:common/output_view_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput


class RcpspView(OutputViewBase[RcpspInput, RcpspOutput]):
    def size(self, data: RcpspInput) -> dict[str, int]:
        return {"num_tasks": data.num_tasks, "num_resources": data.num_resources}

    def metrics(self, data: RcpspInput, output: RcpspOutput) -> dict[str, float]:
        finish = max(s + p for s, p in zip(output.starts, data.durations, strict=True))
        return {
            "makespan": float(output.makespan),
            "last_finish": float(finish),
            "ratio_to_horizon": output.makespan / data.horizon,
        }

    def segments(self, data: RcpspInput, output: RcpspOutput) -> list[Segment]:
        """作業を行、開始から終了までを棒にする(先頭の 30 作業だけ)。"""
        return [
            Segment(lane=f"作業 {j}", start=s, end=s + data.durations[j], label=f"{j}")
            for j, s in enumerate(output.starts[:30])
        ]
