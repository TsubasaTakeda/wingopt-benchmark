"""ジョブショップスケジューリング問題の検証。

制約(仕事の中の順序・機械の重なり・makespan までに終わる)を確かめ、目的項(makespan)を出力から読む。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.job_shop.dtos import JobShopInput, JobShopOutput

Data = JobShopInput
Out = JobShopOutput


class JobShopValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_precedence_constraint(self, data: Data, output: Out) -> list[str]:
        """仕事ごとに、作業は順番どおり:作業 (j, k) が終わってから (j, k+1) を始める。"""
        if [len(r) for r in output.starts] != [len(r) for r in data.durations]:
            return ["出力の開始時刻の形が入力と違う"]
        s, p = output.starts, data.durations
        return [
            f"仕事 {j} の作業 {k + 1} が {s[j][k + 1]} に始まり、"
            f"作業 {k} の終了 {s[j][k] + p[j][k]} より前"
            for j, row in enumerate(s)
            for k in range(len(row) - 1)
            if s[j][k] + p[j][k] > s[j][k + 1]
        ]

    def _check_no_overlap_constraint(self, data: Data, output: Out) -> list[str]:
        """どの機械も、同時に 1 つの作業しかしない。"""
        s, p = output.starts, data.durations
        return [
            f"機械 {data.machines[a][b]} で作業 ({a}, {b}) と ({c}, {d}) が重なる"
            for (a, b), (c, d) in data.machine_pairs()
            if s[a][b] < s[c][d] + p[c][d] and s[c][d] < s[a][b] + p[a][b]
        ]

    def _check_completion_constraint(self, data: Data, output: Out) -> list[str]:
        """どの作業も時刻 0 以降に始まり、makespan までに終わる。"""
        s, p = output.starts, data.durations
        return [
            f"作業 ({j}, {k}) の開始 {s[j][k]}・終了 {s[j][k] + p[j][k]} が "
            f"0〜{output.makespan} の外"
            for j, k in data.operations
            if s[j][k] < 0 or s[j][k] + p[j][k] > output.makespan
        ]

    # ===== 目的項 =====

    def _compute_makespan_objective(self, data: Data, output: Out) -> float:
        """全ての作業が終わる時刻(出力の makespan)。

        どの作業もこれまでに終わるのは completion で確かめる。
        """
        return float(output.makespan)
