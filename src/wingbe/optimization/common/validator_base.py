"""解の検証の基底 ValidatorBase と結果 ValidationResult。

有効な制約ごとに違反を数え、目的項を出力から再計算して、ソルバーの申告値と相対 1e-6 で突き合わせる。
関連:optimizer_base.py(申告値を作る)、problems/*/validator.py。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping

from pydantic import BaseModel, Field

OBJECTIVE_RTOL = 1e-6


class Violation(BaseModel):
    constraint: str
    message: str


class ObjectiveMismatch(BaseModel):
    term: str
    reported: float
    recomputed: float


class ValidationResult(BaseModel):
    violations: list[Violation] = Field(default_factory=list)
    # 出力から再計算した目的項の値
    objective_terms: dict[str, float] = Field(default_factory=dict)
    objective_mismatches: list[ObjectiveMismatch] = Field(default_factory=list)

    @property
    def feasible(self) -> bool:
        return not self.violations

    @property
    def ok(self) -> bool:
        """実行可能で、目的値の再計算も申告と一致する。"""
        return self.feasible and not self.objective_mismatches


class ValidatorBase[In: BaseModel, Out: BaseModel](ABC):
    @abstractmethod
    def _checkers(self) -> Mapping[str, Callable[[In, Out], list[str]]]:
        """制約名 → 違反の説明の列を返す関数(違反が無ければ空)。"""

    @abstractmethod
    def _terms(self) -> Mapping[str, Callable[[In, Out], float]]:
        """目的項名 → 出力からその値を計算する関数。"""

    def constraint_names(self) -> set[str]:
        return set(self._checkers())

    def term_names(self) -> set[str]:
        return set(self._terms())

    def validate(
        self,
        data: In,
        output: Out,
        constraints: tuple[str, ...],
        reported: Mapping[str, float],
    ) -> ValidationResult:
        checkers = self._checkers()
        violations = [
            Violation(constraint=name, message=message)
            for name in constraints
            for message in checkers[name](data, output)
        ]
        terms = self._terms()
        recomputed = {name: terms[name](data, output) for name in reported}
        mismatches = [
            ObjectiveMismatch(term=name, reported=value, recomputed=recomputed[name])
            for name, value in reported.items()
            if abs(value - recomputed[name]) > OBJECTIVE_RTOL * max(1.0, abs(recomputed[name]))
        ]
        return ValidationResult(
            violations=violations, objective_terms=recomputed, objective_mismatches=mismatches
        )
