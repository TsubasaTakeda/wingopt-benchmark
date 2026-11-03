"""集合被覆問題の入力 SetCoverInput と出力 SetCoverOutput。

集合 s(費用 costs[s]、覆う要素 sets[s])のどれを選ぶかを決める。どの要素 e も、選んだ集合の
どれか 1 つ以上に含まれるようにする。関連:validator.py、formulations/。
"""

from __future__ import annotations

from functools import cached_property

from pydantic import BaseModel, Field, model_validator


class SetCoverInput(BaseModel):
    # 要素の数(要素は 0..num_elements-1)
    num_elements: int = Field(ge=1)
    # costs[s]:集合 s を選ぶ費用
    costs: list[float] = Field(min_length=1)
    # sets[s]:集合 s が覆う要素の番号(重複なし)
    sets: list[list[int]]

    @model_validator(mode="after")
    def _shapes(self) -> SetCoverInput:
        if len(self.sets) != self.num_sets:
            raise ValueError("sets の長さは集合の数(costs の長さ)にする")
        if any(not 0 <= e < self.num_elements for s in self.sets for e in s):
            raise ValueError("sets に範囲外の要素がある")
        if any(not covering for covering in self.sets_covering):
            raise ValueError("どの集合にも含まれない要素がある(実行不能)")
        return self

    @property
    def num_sets(self) -> int:
        return len(self.costs)

    @cached_property
    def sets_covering(self) -> list[list[int]]:
        """sets_covering[e]:要素 e を含む集合の番号。"""
        covering: list[list[int]] = [[] for _ in range(self.num_elements)]
        for s, elements in enumerate(self.sets):
            for e in elements:
                covering[e].append(s)
        return covering


class SetCoverOutput(BaseModel):
    # chosen[s]:集合 s を選ぶなら True
    chosen: list[bool]
