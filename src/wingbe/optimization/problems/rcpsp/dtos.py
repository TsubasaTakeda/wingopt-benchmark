"""RCPSP の入力 RcpspInput と出力 RcpspOutput。

作業 j は durations[j] の時間かかり、その間ずっと資源 k を demands[j][k] だけ使う。
資源 k を同時に使える量は capacities[k]。作業 j が終わってから successors[j] の作業を始める。
最後の作業の終了(makespan)を最小にする。出力は作業ごとの開始時刻と makespan
(全ての作業はこれまでに終わる)。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class RcpspInput(BaseModel):
    # durations[j]:作業 j の時間(1 以上の整数)
    durations: list[int] = Field(min_length=1)
    # demands[j][k]:作業 j が使う資源 k の量(0 以上の整数)
    demands: list[list[int]]
    # capacities[k]:資源 k を同時に使える量
    capacities: list[int] = Field(min_length=1)
    # successors[j]:作業 j が終わってから始める作業(番号は j より大きい。番号の順が先行関係の順)
    successors: list[list[int]]
    # 時刻の上限 H(実行できる予定の 1 つの makespan。開始時刻の範囲と時刻の添字に使う)
    horizon: int = Field(ge=1)

    @model_validator(mode="after")
    def _shapes(self) -> RcpspInput:
        n, r = self.num_tasks, self.num_resources
        if len(self.demands) != n or any(len(row) != r for row in self.demands):
            raise ValueError("demands は (作業の数, 資源の数) にする")
        if len(self.successors) != n:
            raise ValueError("successors の長さは作業の数にする")
        if any(not j < s < n for j, row in enumerate(self.successors) for s in row):
            raise ValueError("後の作業の番号は、その作業より大きく作業の数未満にする")
        if any(p < 1 for p in self.durations):
            raise ValueError("作業の時間は 1 以上にする")
        if any(self.demands[j][k] > self.capacities[k] for j in range(n) for k in range(r)):
            raise ValueError("作業の使用量は資源の容量以下にする")
        if any(p > self.horizon for p in self.durations):
            raise ValueError("時刻の上限は作業の時間以上にする")
        return self

    @property
    def num_tasks(self) -> int:
        return len(self.durations)

    @property
    def num_resources(self) -> int:
        return len(self.capacities)

    @property
    def precedences(self) -> list[tuple[int, int]]:
        """先行関係 (i, j):作業 i が終わってから j を始める。"""
        return [(i, j) for i, row in enumerate(self.successors) for j in row]

    def start_times(self, j: int) -> range:
        """作業 j の開始時刻の候補 0〜H − p_j。"""
        return range(self.horizon - self.durations[j] + 1)

    def running_starts(self, j: int, t: int) -> range:
        """時刻 t に作業 j が動いている開始時刻 τ(t − p_j < τ <= t)。"""
        return range(
            max(0, t - self.durations[j] + 1), min(t, self.horizon - self.durations[j]) + 1
        )


class RcpspOutput(BaseModel):
    # starts[j]:作業 j の開始時刻
    starts: list[int]
    # 全ての作業が終わる時刻(どの作業の終了もこれ以下)
    makespan: int
