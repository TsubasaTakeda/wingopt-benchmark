"""入力を作るローダーの基底 DataLoaderBase。パラメータは pydantic のモデルで検証する。

YAML の instances[].params をそのまま受け取り、未知のキーや範囲外の値は実行前にエラーにする。
関連:problem_spec.py(ローダーの登録)、problems/*/data_loaders/。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any, ClassVar

from pydantic import BaseModel


class DataLoaderBase[P: BaseModel, In: BaseModel](ABC):
    """パラメータ P と seed から入力 In を作る。"""

    params_model: ClassVar[type[BaseModel]]

    def validate_params(self, raw: Mapping[str, Any]) -> P:
        params: P = self.params_model.model_validate(dict(raw))  # type: ignore[assignment]
        return params

    def load(self, raw: Mapping[str, Any], seed: int) -> In:
        return self._load(self.validate_params(raw), seed)

    @abstractmethod
    def _load(self, params: P, seed: int) -> In: ...
