"""箱詰め問題の入力 BinPackingInput と出力 BinPackingOutput。

品物 i(大きさ sizes[i])を、容量 capacity の箱(最大 max_bins 個)に詰める。出力は品物ごとの箱の番号。
関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class BinPackingInput(BaseModel):
    capacity: int = Field(gt=0)
    sizes: list[int] = Field(min_length=1)
    # 使ってよい箱の数(定式化の箱の添字の範囲)。First Fit Decreasing の箱の数を使う
    max_bins: int = Field(gt=0)

    @model_validator(mode="after")
    def _items_fit(self) -> BinPackingInput:
        if any(not 0 < s <= self.capacity for s in self.sizes):
            raise ValueError("品物の大きさは 1 以上、容量以下にする")
        return self

    @property
    def num_items(self) -> int:
        return len(self.sizes)


class BinPackingOutput(BaseModel):
    # 品物 i を入れた箱の番号(入れていなければ -1)
    bin_of_item: list[int]

    def loads(self, data: BinPackingInput) -> dict[int, int]:
        """箱の番号 → 詰めた大きさの合計(使った箱だけ)。"""
        loads: dict[int, int] = {}
        for item, b in enumerate(self.bin_of_item):
            if b >= 0:
                loads[b] = loads.get(b, 0) + data.sizes[item]
        return loads
