"""一般化割当問題の検証。制約(どの仕事も 1 人に割り当てる・担当の容量)を確かめ、目的項(割り当ての
費用)を出力から求め直す。名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。
関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.generalized_assignment.dtos import GapInput, GapOutput

# 制約の許容誤差(相対)
FEAS_TOL = 1e-6

Data = GapInput
Out = GapOutput


class GapValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_job_is_assigned_constraint(self, data: Data, output: Out) -> list[str]:
        """どの仕事も、担当のちょうど 1 人に割り当てる。"""
        if len(output.agent_of_job) != data.num_jobs:
            return ["agent_of_job の長さが仕事の数と違う"]
        return [
            f"仕事 {j} の担当 {a} が範囲外(割り当てていない)"
            for j, a in enumerate(output.agent_of_job)
            if not 0 <= a < data.num_agents
        ]

    def _check_capacity_constraint(self, data: Data, output: Out) -> list[str]:
        """担当が使う資源の合計は容量以下。"""
        return [
            f"担当 {i} の資源 {output.load(data, i):.6g} が容量 {b:.6g} を超える"
            for i, b in enumerate(data.capacities)
            if output.load(data, i) > b + FEAS_TOL * max(1.0, abs(b))
        ]

    # ===== 目的項 =====

    def _compute_assignment_cost_objective(self, data: Data, output: Out) -> float:
        """割り当ての費用の合計 Σ_ij c_ij x_ij(割り当てていない仕事は数えない)。"""
        return sum(
            data.costs[a][j] for j, a in enumerate(output.agent_of_job) if 0 <= a < data.num_agents
        )
