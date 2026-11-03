"""1 回の求解の設定 OptimizationConfig と、ソルバー名・モデラー名・時間制限の掛け方の列挙。

モデラーごとに使えるソルバーは MODELER_SOLVERS で決める(実験の検証で使う)。
関連:optimizer_base.py(設定を受け取る)、benchmark/experiment.py(YAML から作る)。
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator

ParamValue = bool | int | float | str
# 辞書式目的の 1 レベル:目的項名 → 重み。目的は常に最小化(最大化したい項は負の重み)
ObjectiveLevel = dict[str, float]


class SolverName(StrEnum):
    CBC = "cbc"
    SCIP = "scip"
    CPSAT = "cpsat"
    WINGOPT_LP = "wingopt.lp"
    WINGOPT_MIP = "wingopt.mip"
    # wingopt の CP(伝播と深さ優先の探索)と局所探索。整数・0-1 変数だけを扱う
    WINGOPT_CP = "wingopt.cp"
    WINGOPT_LS = "wingopt.ls"
    HIGHS = "highs"
    GLPK = "glpk"
    # OR-Tools の LP ソルバー(pywraplp 経由):GLOP(単体法)・PDLP(一次法)・CLP(Clp を直接)
    GLOP = "glop"
    PDLP = "pdlp"
    CLP = "clp"


class ModelerName(StrEnum):
    PULP = "pulp"
    PYSCIPOPT = "pyscipopt"
    CPSAT = "cpsat"
    WINGOPT = "wingopt"
    HIGHSPY = "highspy"
    # OR-Tools の線形計画のモデラー(pywraplp)
    ORTOOLS = "ortools"
    # GLPK(swiglpk)。モデラーが無いため、このベンチの小さな線形式の層(linear_builder.py)で組み立てる
    GLPK = "glpk"
    # 基底クラスのテスト用(実際のソルバーを使わない)
    FAKE = "fake"


MODELER_SOLVERS: dict[ModelerName, frozenset[SolverName]] = {
    ModelerName.PULP: frozenset({SolverName.CBC}),
    ModelerName.PYSCIPOPT: frozenset({SolverName.SCIP}),
    ModelerName.CPSAT: frozenset({SolverName.CPSAT}),
    ModelerName.WINGOPT: frozenset(
        {
            SolverName.WINGOPT_LP,
            SolverName.WINGOPT_MIP,
            SolverName.WINGOPT_CP,
            SolverName.WINGOPT_LS,
        }
    ),
    ModelerName.HIGHSPY: frozenset({SolverName.HIGHS}),
    ModelerName.ORTOOLS: frozenset({SolverName.GLOP, SolverName.PDLP, SolverName.CLP}),
    ModelerName.GLPK: frozenset({SolverName.GLPK}),
    ModelerName.FAKE: frozenset(SolverName),
}


class TimelimitScope(StrEnum):
    # 全レベルで共有する(残り時間を次のレベルへ)
    TOTAL = "total"
    # レベルごとに同じ時間を与える
    PER_PRIORITY = "per_priority"


class OptimizationConfig(BaseModel):
    """1 回の求解の設定。時間制限は求解の時間だけに掛ける(構築の時間は含めない)。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    solver: SolverName
    timelimit: float = Field(gt=0)
    timelimit_scope: TimelimitScope = TimelimitScope.TOTAL
    threads: int = Field(default=1, ge=1)
    seed: int = 0
    constraints: tuple[str, ...]
    # 優先度順(先頭が最優先)
    objective: tuple[ObjectiveLevel, ...] = Field(min_length=1)
    solver_params: dict[str, ParamValue] = Field(default_factory=dict)
    # ソルバーのログの書き出し先(None なら書かない)
    log_path: str | None = None
    # 上のレベルの目的値を固定するときの許容誤差:best + max(abs_tol, rel_tol·|best|)
    abs_tol: float = Field(default=1e-6, ge=0)
    rel_tol: float = Field(default=1e-6, ge=0)

    @field_validator("objective")
    @classmethod
    def _levels_not_empty(cls, levels: tuple[ObjectiveLevel, ...]) -> tuple[ObjectiveLevel, ...]:
        if any(len(level) == 0 for level in levels):
            raise ValueError("目的の各レベルには目的項が 1 つ以上必要です")
        return levels

    def term_names(self) -> set[str]:
        """どれかのレベルで使う目的項名。"""
        return {name for level in self.objective for name in level}
