"""1 回分の結果のファイル RunRecord と、実行した環境 Environment。

環境は CPU・OS・Python・ソルバーの版・commit。
results/<実験>/runs/<Run.key()>.json に 1 回 = 1 ファイルで書く。一時ファイルからの置き換えで書き、
途中で止まったファイルを残さない(ファイルがあれば終わった扱い)。関連:worker.py、runner.py。
"""

from __future__ import annotations

import os
import platform
import subprocess
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

from pydantic import BaseModel, Field

from wingbe.benchmark.experiment import Run
from wingbe.optimization.usecases.solve_usecase import SolveResult

ROOT = Path(__file__).resolve().parents[3]
PACKAGES = ["wingopt-bench", "pulp", "cbcbox", "pyscipopt", "ortools", "wingopt"]


class Environment(BaseModel):
    platform: str
    processor: str
    cpu_count: int | None
    python: str
    packages: dict[str, str | None]
    # リポジトリ名 → commit(変更が残っていれば末尾に +dirty)
    commits: dict[str, str | None]


class RunRecord(BaseModel):
    run: Run
    result: SolveResult
    environment: Environment
    started_at: str
    # 子プロセスの起動から終了まで(構築・求解・検証を含む)
    wall_time_sec: float
    stderr_tail: str | None = None
    extra: dict[str, str] = Field(default_factory=dict)


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def environment() -> Environment:
    return Environment(
        platform=platform.platform(),
        processor=platform.processor(),
        cpu_count=os.cpu_count(),
        python=platform.python_version(),
        packages={name: _version(name) for name in PACKAGES},
        commits={"wingopt-bench": _commit(ROOT), "wingopt": _commit(ROOT.parent / "wingopt")},
    )


def write_record(record: RunRecord, path: Path) -> None:
    """一時ファイルに書いてから置き換える(途中で止まっても壊れたファイルを残さない)。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(record.model_dump_json(indent=2), encoding="utf-8")
    tmp.replace(path)


def read_record(path: Path) -> RunRecord:
    return RunRecord.model_validate_json(path.read_text(encoding="utf-8"))


def _version(name: str) -> str | None:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def _commit(repo: Path) -> str | None:
    def git(*args: str) -> str:
        out = subprocess.run(
            ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
        )
        return out.stdout.strip()

    try:
        commit = git("rev-parse", "HEAD")
        dirty = git("status", "--porcelain", "--untracked-files=no")
    except OSError, subprocess.CalledProcessError:
        return None
    return commit + ("+dirty" if dirty else "")
