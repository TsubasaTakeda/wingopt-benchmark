"""RCPSP の検証。制約(先行関係・資源の容量・makespan までに終わる)を確かめ、目的項(makespan)を
出力から読む。名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput, RcpspOutput

Data = RcpspInput
Out = RcpspOutput


class RcpspValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_precedence_constraint(self, data: Data, output: Out) -> list[str]:
        """作業 i が終わってから、後の作業 j を始める。"""
        if len(output.starts) != data.num_tasks:
            return [f"出力の作業の数 {len(output.starts)} が入力 {data.num_tasks} と違う"]
        s, p = output.starts, data.durations
        return [
            f"作業 {j} が {s[j]} に始まり、前の作業 {i} の終了 {s[i] + p[i]} より前"
            for i, j in data.precedences
            if s[i] + p[i] > s[j]
        ]

    def _check_resource_constraint(self, data: Data, output: Out) -> list[str]:
        """どの時刻でも、動いている作業の使用量の合計は資源の容量以下。"""
        s, p = output.starts, data.durations
        end = max((a + b for a, b in zip(s, p, strict=True)), default=0)
        problems: list[str] = []
        for k, capacity in enumerate(data.capacities):
            for t in range(max(0, min(s, default=0)), end):
                used = sum(
                    data.demands[j][k] for j in range(data.num_tasks) if s[j] <= t < s[j] + p[j]
                )
                if used > capacity:
                    problems.append(
                        f"時刻 {t} の資源 {k} の使用量 {used} が容量 {capacity} を超える"
                    )
        return problems

    def _check_completion_constraint(self, data: Data, output: Out) -> list[str]:
        """どの作業も時刻 0 以降に始まり、makespan までに終わる。"""
        s, p = output.starts, data.durations
        return [
            f"作業 {j} の開始 {s[j]}・終了 {s[j] + p[j]} が 0〜{output.makespan} の外"
            for j in range(data.num_tasks)
            if s[j] < 0 or s[j] + p[j] > output.makespan
        ]

    # ===== 目的項 =====

    def _compute_makespan_objective(self, data: Data, output: Out) -> float:
        """全ての作業が終わる時刻(出力の makespan)。

        どの作業もこれまでに終わるのは completion で確かめる。
        """
        return float(output.makespan)
