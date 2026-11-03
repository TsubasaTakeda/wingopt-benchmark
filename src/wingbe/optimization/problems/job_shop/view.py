"""ジョブショップスケジューリング問題の見せ方。指標(makespan・最後の作業の実際の終了・機械の稼働率)と、
機械ごとのガントチャート(色は仕事)。関連:common/output_view_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.job_shop.dtos import JobShopInput, JobShopOutput


class JobShopView(OutputViewBase[JobShopInput, JobShopOutput]):
    def size(self, data: JobShopInput) -> dict[str, int]:
        return {"num_jobs": data.num_jobs, "num_machines": data.num_machines}

    def metrics(self, data: JobShopInput, output: JobShopOutput) -> dict[str, float]:
        s, p = output.starts, data.durations
        finish = max(s[j][k] + p[j][k] for j, k in data.operations)
        busy = sum(p[j][k] for j, k in data.operations)
        return {
            "makespan": float(output.makespan),
            "last_finish": float(finish),
            "utilization": busy / (data.num_machines * finish) if finish else 0.0,
        }

    def segments(self, data: JobShopInput, output: JobShopOutput) -> list[Segment]:
        """機械を行、作業を棒にする(色は仕事)。"""
        s, p = output.starts, data.durations
        return [
            Segment(
                lane=f"機械 {data.machines[j][k]}",
                start=s[j][k],
                end=s[j][k] + p[j][k],
                label=f"{j}-{k}",
                group=f"仕事 {j}",
            )
            for j, k in data.operations
        ]
