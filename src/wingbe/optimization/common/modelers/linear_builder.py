"""モデラーを持たないソルバー(GLPK)のための、小さな線形式の層 LinearModel・LinExpr・LinConstraint。

定式化は他のモデラーと同じように `x[i] + 2 * y <= 5` と書け、LinearModel が列(変数)と行(制約)の
表にまとめる。ソルバーへの受け渡し(疎行列にする)は各モデラーの基底(glpk_optimizer.py)が行う。
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field

Number = int | float


class LinExpr:
    """線形式 Σ coefs[j]·x_j + constant(j は列の番号)。"""

    __slots__ = ("coefs", "constant")

    def __init__(self, coefs: dict[int, float] | None = None, constant: float = 0.0) -> None:
        self.coefs: dict[int, float] = coefs or {}
        self.constant = constant

    def _combine(self, other: LinExpr | Number, sign: float) -> LinExpr:
        coefs = dict(self.coefs)
        if isinstance(other, LinExpr):
            for j, c in other.coefs.items():
                coefs[j] = coefs.get(j, 0.0) + sign * c
            return LinExpr(coefs, self.constant + sign * other.constant)
        return LinExpr(coefs, self.constant + sign * float(other))

    def __add__(self, other: LinExpr | Number) -> LinExpr:
        return self._combine(other, 1.0)

    def __radd__(self, other: Number) -> LinExpr:
        return self._combine(other, 1.0)

    def __sub__(self, other: LinExpr | Number) -> LinExpr:
        return self._combine(other, -1.0)

    def __rsub__(self, other: Number) -> LinExpr:
        return (-self)._combine(other, 1.0)

    def __mul__(self, factor: Number) -> LinExpr:
        return LinExpr({j: c * factor for j, c in self.coefs.items()}, self.constant * factor)

    def __rmul__(self, factor: Number) -> LinExpr:
        return self * factor

    def __neg__(self) -> LinExpr:
        return self * -1.0

    # 比較(<=・>=)は制約を作る。等式は == ではなく equal_to を使う(== は Python の等しさのまま)
    def __le__(self, other: LinExpr | Number) -> LinConstraint:
        return LinConstraint.of(self - other, -math.inf, 0.0)

    def __ge__(self, other: LinExpr | Number) -> LinConstraint:
        return LinConstraint.of(self - other, 0.0, math.inf)

    def equal_to(self, other: LinExpr | Number) -> LinConstraint:
        """等式の制約 self = other。"""
        return LinConstraint.of(self - other, 0.0, 0.0)

    def value(self, values: list[float]) -> float:
        """列の値 values で式の値を求める。"""
        return self.constant + sum(c * values[j] for j, c in self.coefs.items())


@dataclass(frozen=True)
class LinConstraint:
    """lower <= Σ coefs[j]·x_j <= upper(式の定数は左右に移してある)。"""

    coefs: dict[int, float]
    lower: float
    upper: float

    @staticmethod
    def of(diff: LinExpr, lower: float, upper: float) -> LinConstraint:
        """diff(= 左辺 − 右辺)が [lower, upper] に入る、を定数を移して表す。"""
        return LinConstraint(diff.coefs, lower - diff.constant, upper - diff.constant)


@dataclass(frozen=True)
class Column:
    name: str
    lower: float
    upper: float
    integer: bool


@dataclass
class LinearModel:
    """列(変数)と行(制約)の表。"""

    columns: list[Column] = field(default_factory=list)
    rows: list[tuple[str, LinConstraint]] = field(default_factory=list)

    def add_var(
        self, name: str, lower: float = 0.0, upper: float = math.inf, integer: bool = False
    ) -> LinExpr:
        """列を 1 つ足し、その変数だけの式を返す。"""
        self.columns.append(Column(name, lower, upper, integer))
        return LinExpr({len(self.columns) - 1: 1.0})

    def add_binary(self, name: str) -> LinExpr:
        return self.add_var(name, 0.0, 1.0, integer=True)

    def add_constraint(self, constraint: LinConstraint, name: str) -> None:
        self.rows.append((name, constraint))

    @property
    def has_integer(self) -> bool:
        return any(c.integer for c in self.columns)


def lin_sum(items: Iterable[LinExpr | Number]) -> LinExpr:
    """式の和(空なら 0)。

    係数の表を 1 つだけ作って足し込む(+ を繰り返すと、項の数の 2 乗の時間になる)。
    """
    coefs: dict[int, float] = {}
    constant = 0.0
    for item in items:
        if isinstance(item, LinExpr):
            for j, c in item.coefs.items():
                coefs[j] = coefs.get(j, 0.0) + c
            constant += item.constant
        else:
            constant += float(item)
    return LinExpr(coefs, constant)
