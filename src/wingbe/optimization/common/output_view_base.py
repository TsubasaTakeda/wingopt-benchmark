"""解の見せ方の基底 OutputViewBase。

指標(metrics)、ガントチャート用の区間(segments)、入力の大きさ(size)を返す。

レポートとダッシュボードは、問題ごとの違いをこの 3 つだけで受け取る。
関連:problems/*/view.py、reporting/、dashboard/。
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel


class Segment(BaseModel):
    """ガントチャートの 1 本の棒。lane は行(機械・箱など)、group は色分けの単位。"""

    lane: str
    start: float
    end: float
    label: str
    group: str | None = None


class OutputViewBase[In: BaseModel, Out: BaseModel](ABC):
    @abstractmethod
    def size(self, data: In) -> dict[str, int]:
        """入力の大きさ(例 num_items)。レポートで大きさごとに分けるのに使う。"""

    @abstractmethod
    def metrics(self, data: In, output: Out) -> dict[str, float]: ...

    def segments(self, data: In, output: Out) -> list[Segment]:
        return []
