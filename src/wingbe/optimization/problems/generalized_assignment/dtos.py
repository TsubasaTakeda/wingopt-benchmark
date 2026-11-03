"""一般化割当問題の入力 GapInput と出力 GapOutput。

仕事 j を、担当 i(容量 capacities[i])のちょうど 1 人に割り当てる。担当 i が仕事 j をすると、費用
costs[i][j] がかかり、資源 resources[i][j] を使う。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class GapInput(BaseModel):
    # costs[i][j]:担当 i が仕事 j をする費用
    costs: list[list[float]] = Field(min_length=1)
    # resources[i][j]:担当 i が仕事 j をするときに使う資源の量
    resources: list[list[float]]
    # capacities[i]:担当 i が使える資源の量
    capacities: list[float]

    @model_validator(mode="after")
    def _shapes(self) -> GapInput:
        m, n = self.num_agents, self.num_jobs
        for name in ("costs", "resources"):
            table = getattr(self, name)
            if len(table) != m or any(len(row) != n for row in table):
                raise ValueError(f"{name} の形は (担当の数, 仕事の数) にする")
        if len(self.capacities) != m:
            raise ValueError("capacities の長さは担当の数にする")
        return self

    @property
    def num_agents(self) -> int:
        return len(self.costs)

    @property
    def num_jobs(self) -> int:
        return len(self.costs[0])


class GapOutput(BaseModel):
    # agent_of_job[j]:仕事 j の担当(割り当てていなければ -1)
    agent_of_job: list[int]

    def load(self, data: GapInput, i: int) -> float:
        """担当 i が使う資源の量 Σ_j a_ij x_ij。"""
        return sum(data.resources[i][j] for j, a in enumerate(self.agent_of_job) if a == i)
