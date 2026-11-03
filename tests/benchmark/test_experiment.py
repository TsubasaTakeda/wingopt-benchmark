"""実験の YAML の検証と展開のテスト。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from wingbe.benchmark.experiment import Experiment, expand, load_experiment

CONFIGS = Path(__file__).resolve().parents[2] / "configs"


def experiment(**override: Any) -> dict[str, Any]:
    raw: dict[str, Any] = {
        "name": "t",
        "problem": "bin_packing",
        "run": {"timelimit": 5, "seeds": [0, 1], "repeat": 2},
        "instances": [{"loader": "random", "params": {"num_items": 4}}],
        "variants": [{"name": "a", "formulation": "assignment/pulp", "solver": "cbc"}],
    }
    raw.update(override)
    return raw


def variant(**override: Any) -> list[dict[str, Any]]:
    return [{"name": "a", "formulation": "assignment/pulp", "solver": "cbc", **override}]


@pytest.mark.parametrize(
    "path", sorted([*CONFIGS.glob("*.yaml"), *CONFIGS.glob("issues/*.yaml")]), ids=lambda p: p.stem
)
def test_every_config_is_valid(path: Path) -> None:
    assert expand(load_experiment(path))


def test_issue_configs_are_named_after_the_issue() -> None:
    # configs/issues/<ID>.yaml の実験名は issue_<ID>(結果の置き場所が本番と混ざらない)
    for path in CONFIGS.glob("issues/*.yaml"):
        assert load_experiment(path).name == f"issue_{path.stem}"


def test_quick_keeps_the_smallest_instance_and_the_first_seed() -> None:
    raw = experiment(
        run={"timelimit": 60, "seeds": [3, 4], "repeat": 2},
        instances=[
            {"loader": "random", "params": {"num_items": 4}},
            {"loader": "random", "params": {"num_items": 8}},
        ],
    )
    quick = Experiment.model_validate(raw).quick()
    assert quick.name == "t_quick"
    assert [i.params["num_items"] for i in quick.instances] == [4]
    assert (quick.run.timelimit, quick.run.seeds, quick.run.repeat) == (10, (3,), 1)
    assert [r.request.seed for r in expand(quick)] == [3]


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"typo": 1}, "typo"),
        ({"problem": "nope"}, "未知の問題"),
        ({"variants": variant(formulation="nope/pulp")}, "未知の定式化"),
        ({"variants": variant(solver="scip")}, "非対応"),
        ({"variants": variant(constraints=["nope"])}, "未知の制約"),
        ({"variants": variant(objective=[{"nope": 1}])}, "未知の目的項"),
        ({"variants": variant() + variant()}, "重複"),
        ({"instances": [{"loader": "random", "params": {"num_items": 0}}]}, "num_items"),
        # 指定できない設定は実行前にエラーにする
        ({"variants": variant(solver_params={"nope": 1})}, "COIN_CMD"),
        ({"variants": variant(solver_params={"timeLimit": 5})}, "COIN_CMD"),
        (
            {
                "run": {"timelimit": 5, "threads": 2},
                "variants": variant(formulation="assignment/pyscipopt", solver="scip"),
            },
            "threads",
        ),
        (
            {
                "run": {"timelimit": 5, "threads": 2},
                "variants": variant(formulation="assignment/wingopt", solver="wingopt.mip"),
            },
            "threads",
        ),
        (
            {
                "variants": variant(
                    formulation="assignment/pyscipopt",
                    solver="scip",
                    solver_params={"limits/nope": 1},
                )
            },
            "SCIP のパラメータではありません",
        ),
        (
            {
                "variants": variant(
                    formulation="assignment/pyscipopt",
                    solver="scip",
                    solver_params={"limits/time": 1},
                )
            },
            "run: の設定",
        ),
        (
            {
                "variants": variant(
                    formulation="assignment/cpsat", solver="cpsat", solver_params={"num_workers": 8}
                )
            },
            "run: の設定",
        ),
        (
            {
                "variants": variant(
                    formulation="assignment/cpsat", solver="cpsat", solver_params={"nope": 1}
                )
            },
            "SatParameters",
        ),
        (
            {
                "variants": variant(
                    formulation="assignment/wingopt",
                    solver="wingopt.mip",
                    solver_params={"mip.node_selection": "nope"},
                )
            },
            "solver_params が不正",
        ),
    ],
)
def test_invalid_experiment_is_rejected_before_running(
    override: dict[str, Any], message: str
) -> None:
    with pytest.raises(ValidationError, match=message):
        Experiment.model_validate(experiment(**override))


def test_expand_is_the_product_of_instances_seeds_variants_and_repeats() -> None:
    raw = experiment(
        variants=[*variant(), {**variant()[0], "name": "b", "objective": [{"max_load": 1}]}]
    )
    runs = expand(Experiment.model_validate(raw))
    assert len(runs) == 1 * 2 * 2 * 2
    assert len({run.key() for run in runs}) == len(runs)
    # 既定の制約・目的は問題の既定から埋まる
    assert runs[0].request.config.constraints == ("item_is_assigned", "capacity")


def test_key_ignores_display_names() -> None:
    first = expand(Experiment.model_validate(experiment()))[0]
    renamed = expand(
        Experiment.model_validate(experiment(variants=[{**variant()[0], "name": "z"}]))
    )[0]
    assert first.key() == renamed.key()
