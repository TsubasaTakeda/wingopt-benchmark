"""ジョブショップスケジューリング問題の入力 JobShopInput と出力 JobShopOutput。

仕事 j の k 番目の作業(作業 (j, k))は、機械 machines[j][k] で durations[j][k] の時間かかる。
仕事ごとに作業は k の順に行い、1 台の機械は同時に 1 つの作業しかできない。
最後の作業の終了(makespan)を最小にする。出力は作業ごとの開始時刻と makespan
(全ての作業はこれまでに終わる)。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

# 作業 (仕事 j, 仕事の中での順番 k)
Operation = tuple[int, int]


class JobShopInput(BaseModel):
    # machines[j][k]:作業 (j, k) を行う機械
    machines: list[list[int]] = Field(min_length=1)
    # durations[j][k]:作業 (j, k) の時間(1 以上の整数)
    durations: list[list[int]]

    @model_validator(mode="after")
    def _shapes(self) -> JobShopInput:
        if [len(r) for r in self.machines] != [len(r) for r in self.durations]:
            raise ValueError("machines と durations の形を揃える")
        if any(not 0 <= m < self.num_machines for row in self.machines for m in row):
            raise ValueError("機械の番号は 0〜num_machines−1 にする")
        if any(p < 1 for row in self.durations for p in row):
            raise ValueError("作業の時間は 1 以上にする")
        return self

    @property
    def num_jobs(self) -> int:
        return len(self.machines)

    @property
    def num_machines(self) -> int:
        return 1 + max(m for row in self.machines for m in row)

    @property
    def operations(self) -> list[Operation]:
        return [(j, k) for j, row in enumerate(self.machines) for k in range(len(row))]

    @property
    def horizon(self) -> int:
        """全ての作業の時間の合計(1 つずつ順に行っても終わる時刻)。

        開始時刻の上限と大きな M に使う。
        """
        return sum(p for row in self.durations for p in row)

    def operations_on(self, machine: int) -> list[Operation]:
        """機械 machine で行う作業。"""
        return [(j, k) for j, k in self.operations if self.machines[j][k] == machine]

    def machine_pairs(self) -> list[tuple[Operation, Operation]]:
        """同じ機械で行う作業の組(機械ごとに、仕事の番号の小さい方を先に並べる)。"""
        pairs: list[tuple[Operation, Operation]] = []
        for machine in range(self.num_machines):
            ops = self.operations_on(machine)
            pairs += [(a, b) for i, a in enumerate(ops) for b in ops[i + 1 :]]
        return pairs


class JobShopOutput(BaseModel):
    # starts[j][k]:作業 (j, k) の開始時刻
    starts: list[list[int]]
    # 全ての作業が終わる時刻(どの作業の終了もこれ以下)
    makespan: int
