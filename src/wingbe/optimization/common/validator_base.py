"""解の検証の基底 ValidatorBase と結果 ValidationResult。

有効な制約ごとに違反を数え、目的項を出力から再計算して、ソルバーの申告値と相対 1e-6 で突き合わせる。
関連:optimizer_base.py(申告値を作る)、problems/*/validator.py。
"""

from __future__ import annotations

import re
from collections.abc import Mapping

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


class ValidatorBase[In: BaseModel, Out: BaseModel]:
    """出力の検証。制約と目的項は、名前の決まったメソッドとして定義する。

    - 制約:`def _check_<名前>_constraint(self, data, output) -> list[str]`(違反の説明。無ければ空)
    - 目的項:`def _compute_<名前>_objective(self, data, output) -> float`(出力から求めた値)
    """

    def constraint_names(self) -> set[str]:
        return _method_names(self, _CHECK_METHOD)

    def term_names(self) -> set[str]:
        return _method_names(self, _COMPUTE_METHOD)

    def validate(
        self,
        data: In,
        output: Out,
        constraints: tuple[str, ...],
        reported: Mapping[str, float],
    ) -> ValidationResult:
        """constraints に挙げた制約を確かめ、reported(ソルバーの申告)の目的項を出力から求め直す。"""
        violations = [
            Violation(constraint=name, message=message)
            for name in constraints
            for message in getattr(self, f"_check_{name}_constraint")(data, output)
        ]
        recomputed: dict[str, float] = {
            name: getattr(self, f"_compute_{name}_objective")(data, output) for name in reported
        }
        mismatches = [
            ObjectiveMismatch(term=name, reported=value, recomputed=recomputed[name])
            for name, value in reported.items()
            if abs(value - recomputed[name]) > OBJECTIVE_RTOL * max(1.0, abs(recomputed[name]))
        ]
        return ValidationResult(
            violations=violations, objective_terms=recomputed, objective_mismatches=mismatches
        )


_CHECK_METHOD = re.compile(r"^_check_(\w+?)_constraint$")
_COMPUTE_METHOD = re.compile(r"^_compute_(\w+?)_objective$")


def _method_names(obj: object, pattern: re.Pattern[str]) -> set[str]:
    return {m.group(1) for name in dir(obj) if (m := pattern.match(name))}
