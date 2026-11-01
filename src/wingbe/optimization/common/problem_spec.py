"""問題の定義 ProblemSpec と定式化 Formulation、問題の登録簿。

定式化は最適化クラスを「モジュール:クラス」の文字列で持ち、使うときに取り込む(ソルバーが入っていない
ときに、問題全体ではなくその定式化だけを UNAVAILABLE にするため)。問題は
wingbe.optimization.problems.<名前>.spec を取り込むと登録される。関連:usecases/solve_usecase.py。
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from wingbe.optimization.common.config import (
    MODELER_SOLVERS,
    ModelerName,
    ObjectiveLevel,
    SolverName,
)
from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.common.optimizer_base import OptimizerBase
from wingbe.optimization.common.output_view_base import OutputViewBase
from wingbe.optimization.common.validator_base import ValidatorBase

PROBLEMS_PACKAGE = "wingbe.optimization.problems"
DOCS_DIR = Path(__file__).resolve().parents[4] / "docs" / "problems"


@dataclass(frozen=True)
class Formulation:
    """定式化 × モデラー。id は `<定式化名>/<モデラー>`(例 assignment/pulp)。"""

    id: str
    modeler: ModelerName
    # 最適化クラスの場所(例 "wingbe.optimization.problems.bin_packing.formulations.x:Cls")
    optimizer: str
    description: str
    # 問題の解説 Markdown の節へのリンク(例 "bin_packing.md#割り当て型")
    doc: str = ""
    # このモデラーでは同じ問題を表せないときの理由(例:CP-SAT は連続変数と小数の係数を扱えない)。
    # 指定すると optimizer は持たず、実行すると UNSUPPORTED として結果に残る(問題を変えて解かない)
    unsupported: str | None = None

    def __post_init__(self) -> None:
        if self.id.split("/")[-1] != self.modeler.value:
            raise ValueError(f"定式化 ID {self.id} の末尾はモデラー名 {self.modeler} にする")

    @classmethod
    def not_representable(
        cls, id: str, modeler: ModelerName, reason: str, doc: str = ""
    ) -> Formulation:
        """このモデラーでは同じ問題を表せない、という定式化(実行すると UNSUPPORTED)。"""
        return cls(id=id, modeler=modeler, optimizer="", description=reason, doc=doc,
                   unsupported=reason)  # fmt: skip

    @property
    def solvers(self) -> frozenset[SolverName]:
        """このモデラーで使える全ソルバー。

        向き不向きに関わらず全てで解き、扱えなければ UNSUPPORTED として残す。
        """
        return MODELER_SOLVERS[self.modeler]

    def load_optimizer(self) -> type[OptimizerBase[Any, Any]]:
        """最適化クラスを取り込む。ソルバーが入っていなければ ImportError。"""
        if self.unsupported is not None:
            raise TypeError(f"{self.id} は表せない定式化です({self.unsupported})")
        module_name, _, class_name = self.optimizer.partition(":")
        cls: type[OptimizerBase[Any, Any]] = getattr(
            importlib.import_module(module_name), class_name
        )
        return cls


@dataclass(frozen=True)
class ProblemSpec:
    name: str
    loaders: dict[str, DataLoaderBase[Any, Any]]
    formulations: dict[str, Formulation]
    validator: ValidatorBase[Any, Any]
    view: OutputViewBase[Any, Any]
    default_constraints: tuple[str, ...]
    default_objective: tuple[ObjectiveLevel, ...]
    # 出力の型(JSON から読み戻すため)
    output_type: type[Any] = field(default=object)

    @property
    def doc_path(self) -> Path:
        return DOCS_DIR / f"{self.name}.md"

    def __post_init__(self) -> None:
        unknown = set(self.default_constraints) - self.validator.constraint_names()
        if unknown:
            raise ValueError(f"{self.name}: Validator に無い制約 {sorted(unknown)}")
        terms = {name for level in self.default_objective for name in level}
        unknown = terms - self.validator.term_names()
        if unknown:
            raise ValueError(f"{self.name}: Validator に無い目的項 {sorted(unknown)}")
        for key, formulation in self.formulations.items():
            if key != formulation.id:
                raise ValueError(f"{self.name}: 登録のキー {key} と ID {formulation.id} が違う")


_REGISTRY: dict[str, ProblemSpec] = {}


def register(spec: ProblemSpec) -> ProblemSpec:
    _REGISTRY[spec.name] = spec
    return spec


def get_problem(name: str) -> ProblemSpec:
    """問題を名前で取り出す(未登録なら spec モジュールを取り込む)。"""
    if name not in _REGISTRY:
        try:
            importlib.import_module(f"{PROBLEMS_PACKAGE}.{name}.spec")
        except ModuleNotFoundError as error:
            raise KeyError(f"未知の問題 {name}(候補: {problem_names()})") from error
    return _REGISTRY[name]


def problem_names() -> list[str]:
    package = importlib.import_module(PROBLEMS_PACKAGE)
    root = Path(next(iter(package.__path__)))
    return sorted(p.parent.name for p in root.glob("*/spec.py"))
