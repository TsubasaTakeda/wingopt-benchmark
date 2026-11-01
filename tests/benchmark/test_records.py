"""実行した環境の記録のテスト。

固定した wingopt のビルドの情報を読むこと、無ければエラーにすること。
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from wingbe.benchmark.records import WINGOPT_BUILD, environment, wingopt_build

BUILD = {
    "commit": "0123456789abcdef",
    "dirty": True,
    "profile": "release",
    "built_at": "2026-11-01T00:00:00+00:00",
    "wheel": "wingopt-0.0.0-cp310-abi3-win_amd64.whl",
}


def test_reads_build_info(tmp_path: Path) -> None:
    path = tmp_path / "wingopt-build.json"
    path.write_text(json.dumps(BUILD), encoding="utf-8")
    build = wingopt_build(path)
    assert build.profile == "release"
    assert build.label == "0123456789abcdef+dirty(release)"


def test_missing_build_info_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="just wingopt-wheel"):
        wingopt_build(tmp_path / "missing.json")


@pytest.mark.skipif(not WINGOPT_BUILD.exists(), reason="just wingopt-wheel を実行していない")
def test_environment_records_the_pinned_wingopt() -> None:
    env = environment()
    assert env.wingopt_build is not None
    assert env.commits["wingopt"] == env.wingopt_build.label
