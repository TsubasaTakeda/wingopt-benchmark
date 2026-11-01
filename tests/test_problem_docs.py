"""問題の解説 Markdown の検査:必須の節がこの順にあり、必須の図(Mermaid)があり、
MkDocs・Marp・ダッシュボードが共通に読める記法だけを使っていること。
"""

from __future__ import annotations

import re

import pytest

from wingbe.optimization.common.problem_spec import get_problem, problem_names

REQUIRED_SECTIONS = ["実務での例", "問題の定義", "定式化", "定式化ごとの違い"]
# Mermaid の図が必須の節
SECTIONS_WITH_DIAGRAM = {"実務での例", "問題の定義"}
# MkDocs 独自の記法(admonition・折りたたみ・タブ)は使わない
FORBIDDEN = [
    (re.compile(r"^!!! ", re.M), "admonition"),
    (re.compile(r"^\?\?\?", re.M), "折りたたみ"),
    (re.compile(r'^=== "', re.M), "タブ"),
    (re.compile(r"\\\(|\\\[", re.M), r"数式は \( \) ではなく $ $ で書く"),
]


def sections(text: str) -> dict[str, str]:
    """`## 見出し` → 本文。"""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return {parts[k].strip(): parts[k + 1] for k in range(1, len(parts), 2)}


@pytest.mark.parametrize("name", problem_names())
def test_problem_doc_follows_template(name: str) -> None:
    path = get_problem(name).doc_path
    text = path.read_text(encoding="utf-8")
    found = sections(text)
    assert [s for s in found if s in REQUIRED_SECTIONS] == REQUIRED_SECTIONS, path
    for section in SECTIONS_WITH_DIAGRAM:
        assert "```mermaid" in found[section], f"{path}: 「{section}」に Mermaid の図が無い"
    assert "|" in found["定式化ごとの違い"], f"{path}: 「定式化ごとの違い」に比較表が無い"
    for pattern, what in FORBIDDEN:
        assert not pattern.search(text), f"{path}: 使えない記法({what})"


@pytest.mark.parametrize("name", problem_names())
def test_every_formulation_is_listed_in_doc(name: str) -> None:
    spec = get_problem(name)
    table = sections(spec.doc_path.read_text(encoding="utf-8"))["定式化ごとの違い"]
    for formulation_id in spec.formulations:
        assert f"`{formulation_id}`" in table, f"{formulation_id} が比較表に無い"
