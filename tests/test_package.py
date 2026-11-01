"""パッケージが取り込めることを確かめる(土台の確認)。"""

import wingbe


def test_package_imports() -> None:
    assert wingbe.__doc__ is not None
