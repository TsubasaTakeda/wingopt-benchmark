"""実験の YAML の読み込み・検証と、Variant × Instance × seed × repeat の Run への展開。

未知のキー・存在しない問題・定式化・ローダー・制約・目的項、非対応のソルバーの組を実行前にエラーにする。
Run.key() は設定と入力のハッシュで、再開と重複排除に使う(Variant の名前は含めない)。
Experiment.quick() は回帰の確かめ(just bench-quick)用に縮めた実験。関連:runner.py。
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from wingbe.optimization.common.config import (
    ObjectiveLevel,
    OptimizationConfig,
    ParamValue,
    SolverName,
    TimelimitScope,
)
from wingbe.optimization.common.problem_spec import ProblemSpec, get_problem
from wingbe.optimization.usecases.solve_usecase import SolveRequest

_STRICT = ConfigDict(extra="forbid", frozen=True)
# 回帰の確かめ(Experiment.quick)の時間制限の上限
QUICK_TIMELIMIT_SEC = 10.0


class RunSettings(BaseModel):
    model_config = _STRICT

    timelimit: float = Field(gt=0)
    timelimit_scope: TimelimitScope = TimelimitScope.TOTAL
    threads: int = Field(default=1, ge=1)
    seeds: tuple[int, ...] = Field(default=(0,), min_length=1)
    repeat: int = Field(default=1, ge=1)
    # 時間制限に足す余裕。これを超えた子プロセスは強制終了して ERROR にする
    grace_sec: float = Field(default=30, ge=0)


class Defaults(BaseModel):
    model_config = _STRICT

    constraints: tuple[str, ...] | None = None
    objective: tuple[ObjectiveLevel, ...] | None = None


class InstanceSpec(BaseModel):
    model_config = _STRICT

    loader: str
    params: dict[str, Any] = Field(default_factory=dict)
    name: str | None = None

    @property
    def label(self) -> str:
        if self.name is not None:
            return self.name
        return ",".join(f"{k}={v}" for k, v in self.params.items()) or self.loader


class VariantSpec(BaseModel):
    model_config = _STRICT

    name: str
    formulation: str
    solver: SolverName
    solver_params: dict[str, ParamValue] = Field(default_factory=dict)
    constraints: tuple[str, ...] | None = None
    objective: tuple[ObjectiveLevel, ...] | None = None


class Run(BaseModel):
    """1 回の求解。名前(variant・instance_label)は表示用で、key() には含めない。"""

    model_config = ConfigDict(frozen=True)

    experiment: str
    variant: str
    instance_label: str
    instance_index: int
    repeat_index: int
    grace_sec: float
    request: SolveRequest
    # ローダーが作った入力そのもののハッシュ。ローダーを直して入力が変わったら、
    # 別の Run として解き直す
    instance_digest: str

    def key(self) -> str:
        request = self.request.model_dump(mode="json")
        request["config"].pop("log_path", None)
        content = {
            "request": request,
            "repeat": self.repeat_index,
            "instance": self.instance_digest,
        }
        text = json.dumps(content, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(text.encode()).hexdigest()[:16]

    @property
    def wall_limit_sec(self) -> float:
        """子プロセスを強制終了するまでの秒数。"""
        config = self.request.config
        levels = len(config.objective) if config.timelimit_scope == "per_priority" else 1
        return config.timelimit * levels + self.grace_sec


class Experiment(BaseModel):
    model_config = _STRICT

    name: str = Field(pattern=r"^[A-Za-z0-9_\-]+$")
    description: str = ""
    problem: str
    run: RunSettings
    defaults: Defaults = Defaults()
    instances: tuple[InstanceSpec, ...] = Field(min_length=1)
    variants: tuple[VariantSpec, ...] = Field(min_length=1)

    @property
    def spec(self) -> ProblemSpec:
        return get_problem(self.problem)

    def quick(self) -> Experiment:
        """回帰の確かめ用に縮めた実験:最初の(最も小さい)インスタンス・最初の seed・1 回だけ、
        時間制限は 10 秒まで。結果は <名前>_quick に置き、本番の結果と混ぜない。"""
        run = self.run.model_copy(
            update={
                "timelimit": min(self.run.timelimit, QUICK_TIMELIMIT_SEC),
                "seeds": self.run.seeds[:1],
                "repeat": 1,
            }
        )
        update = {"name": f"{self.name}_quick", "run": run, "instances": self.instances[:1]}
        return self.model_copy(update=update)

    def constraints_of(self, variant: VariantSpec) -> tuple[str, ...]:
        if variant.constraints is not None:
            return variant.constraints
        return self.defaults.constraints or self.spec.default_constraints

    def objective_of(self, variant: VariantSpec) -> tuple[ObjectiveLevel, ...]:
        if variant.objective is not None:
            return variant.objective
        return self.defaults.objective or self.spec.default_objective

    @model_validator(mode="after")
    def _check_against_problem(self) -> Experiment:
        try:
            spec = self.spec
        except KeyError as error:
            raise ValueError(str(error)) from error
        names = [v.name for v in self.variants]
        if len(set(names)) != len(names):
            raise ValueError(f"variants の name が重複しています: {names}")
        for instance in self.instances:
            if instance.loader not in spec.loaders:
                raise ValueError(f"未知のローダー {instance.loader}(候補: {sorted(spec.loaders)})")
            spec.loaders[instance.loader].validate_params(instance.params)
        for variant in self.variants:
            _check_variant(self, spec, variant)
        return self


def _check_variant(experiment: Experiment, spec: ProblemSpec, variant: VariantSpec) -> None:
    where = f"variant {variant.name}"
    formulation = spec.formulations.get(variant.formulation)
    if formulation is None:
        raise ValueError(
            f"{where}: 未知の定式化 {variant.formulation}({sorted(spec.formulations)})"
        )
    if variant.solver not in formulation.solvers:
        solvers = sorted(formulation.solvers)
        raise ValueError(f"{where}: {formulation.id} はソルバー {variant.solver} 非対応({solvers})")
    unknown = set(experiment.constraints_of(variant)) - spec.validator.constraint_names()
    if unknown:
        raise ValueError(f"{where}: 未知の制約 {sorted(unknown)}")
    objective = experiment.objective_of(variant)
    unknown = {name for level in objective for name in level} - spec.validator.term_names()
    if unknown:
        raise ValueError(f"{where}: 未知の目的項 {sorted(unknown)}")
    # スレッド数・solver_params など、このソルバーで指定できない設定は実行前にエラーにする
    if formulation.unsupported is not None:
        # 表せない組み合わせは、実行すると UNSUPPORTED として残る(設定の検証は要らない)
        return
    try:
        optimizer = formulation.load_optimizer()
    except ImportError:
        # ソルバーが入っていなければ、実行時に UNAVAILABLE として飛ばす
        return
    try:
        optimizer.check_config(_config(experiment, variant, seed=0))
    except ValueError as error:
        raise ValueError(f"{where}: {error}") from error


def _config(experiment: Experiment, variant: VariantSpec, seed: int) -> OptimizationConfig:
    """Variant の 1 回の求解の設定(既定の制約・目的で埋める)。"""
    settings = experiment.run
    return OptimizationConfig(
        solver=variant.solver,
        timelimit=settings.timelimit,
        timelimit_scope=settings.timelimit_scope,
        threads=settings.threads,
        seed=seed,
        constraints=experiment.constraints_of(variant),
        objective=experiment.objective_of(variant),
        solver_params=variant.solver_params,
    )


def load_experiment(path: Path) -> Experiment:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return Experiment.model_validate(raw)


def expand(experiment: Experiment) -> list[Run]:
    """Instance × Variant × seed × repeat の直積(インスタンスの順に並べる)。"""
    settings = experiment.run
    runs: list[Run] = []
    loaders = experiment.spec.loaders
    for index, instance in enumerate(experiment.instances):
        for seed in settings.seeds:
            data = loaders[instance.loader].load(instance.params, seed)
            digest = hashlib.sha256(data.model_dump_json().encode()).hexdigest()[:16]
            for variant in experiment.variants:
                config = _config(experiment, variant, seed)
                request = SolveRequest(
                    problem=experiment.problem,
                    formulation=variant.formulation,
                    loader=instance.loader,
                    loader_params=instance.params,
                    seed=seed,
                    config=config,
                )
                runs += [
                    Run(
                        experiment=experiment.name,
                        variant=variant.name,
                        instance_label=instance.label,
                        instance_index=index,
                        repeat_index=k,
                        grace_sec=settings.grace_sec,
                        request=request,
                        instance_digest=digest,
                    )
                    for k in range(settings.repeat)
                ]
    return runs
