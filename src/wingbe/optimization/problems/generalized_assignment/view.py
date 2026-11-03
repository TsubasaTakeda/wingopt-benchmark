"""一般化割当問題の見せ方。指標(費用の合計・最も混んだ担当の使用率)と、担当ごとに割り当てた仕事の
資源を積み上げた区間。関連:common/output_view_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.generalized_assignment.dtos import GapInput, GapOutput


class GapView(OutputViewBase[GapInput, GapOutput]):
    def size(self, data: GapInput) -> dict[str, int]:
        return {"num_agents": data.num_agents, "num_jobs": data.num_jobs}

    def metrics(self, data: GapInput, output: GapOutput) -> dict[str, float]:
        usage = [output.load(data, i) / b if b else 0.0 for i, b in enumerate(data.capacities)]
        return {
            "assignment_cost": sum(
                data.costs[a][j]
                for j, a in enumerate(output.agent_of_job)
                if 0 <= a < data.num_agents
            ),
            "max_utilization": max(usage),
        }

    def segments(self, data: GapInput, output: GapOutput) -> list[Segment]:
        """担当を行、割り当てた仕事の資源を棒にする(横軸は資源の量)。"""
        segments: list[Segment] = []
        for i in range(data.num_agents):
            start = 0.0
            for j, a in enumerate(output.agent_of_job):
                if a == i:
                    end = start + data.resources[i][j]
                    lane = f"担当 {i}(容量 {data.capacities[i]:g})"
                    segments.append(Segment(lane=lane, start=start, end=end, label=f"{j}"))
                    start = end
        return segments
