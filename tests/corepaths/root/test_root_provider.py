import sys
from collections.abc import Generator
from pathlib import Path
from types import SimpleNamespace

import pytest
from pytest import MonkeyPatch

from corepaths.paths.core_path import CorePath
from corepaths.root.root_provider import RootProvider


@pytest.fixture(autouse=True)
def reset_root_provider() -> Generator[None]:
    RootProvider._reset()
    yield
    RootProvider._reset()


@pytest.mark.parametrize(
    "root_state, expected",
    [
        ("none", False),
        ("invalid", False),
        ("valid", True),
    ],
    ids=["none", "invalid", "valid"],
)
def test_is_root_valid(tmp_path: Path, root_state: str, expected: bool) -> None:
    if root_state == "none":
        RootProvider._ROOT = None
    elif root_state == "invalid":
        test_path = tmp_path / "test_file"
        test_path.touch()
        RootProvider._ROOT = CorePath(test_path)
    elif root_state == "valid":
        test_path = tmp_path / "test_dir"
        test_path.mkdir()
        RootProvider._ROOT = CorePath(test_path)
    assert RootProvider.is_root_valid() == expected


@pytest.mark.parametrize(
    "error",
    [
        None,
        Exception("test error"),
    ],
    ids=[
        "None",
        "Exception",
    ],
)
def test_root_last_error(error: Exception | None) -> None:
    RootProvider._ERROR = error
    assert RootProvider.root_last_error() is error


@pytest.mark.parametrize(
    "root_state",
    [
        "none",
        "invalid",
    ],
    ids=[
        "none",
        "invalid",
    ],
)
def test_get_root_path_error(tmp_path: Path, root_state: str) -> None:
    if root_state == "none":
        RootProvider._ROOT = None
    else:
        test_path = tmp_path / "test_file"
        test_path.touch()
        RootProvider._ROOT = CorePath(test_path)
    with pytest.raises(RuntimeError):
        RootProvider.get_root_path()


def test_get_root_path_valid(tmp_path: Path) -> None:
    test_path = tmp_path / "test_dir"
    test_path.mkdir()
    RootProvider._ROOT = CorePath(test_path)
    root_path = RootProvider.get_root_path()
    assert isinstance(root_path, CorePath)
    assert root_path == test_path


def test_initialize_valid(tmp_path: Path) -> None:
    test_path = tmp_path / "test_dir"
    test_path.mkdir()
    root = RootProvider.initialize(test_path)
    assert RootProvider.get_root_path() == test_path
    assert isinstance(root, CorePath)
    assert root == test_path


def test_initialize_is_initialized(tmp_path: Path) -> None:
    test_path = tmp_path / "test_dir"
    test_path.mkdir()
    RootProvider._ROOT = CorePath(test_path)
    assert RootProvider.get_root_path() == test_path
    assert RootProvider.initialize(test_path) is None
    assert RootProvider.get_root_path() == test_path
    error = RootProvider.root_last_error()
    assert isinstance(error, RuntimeError)


def test_initialize_invalid_path() -> None:
    test_path = "test_file"
    assert RootProvider.initialize(test_path) is None
    error = RootProvider.root_last_error()
    assert isinstance(error, TypeError)


def test_initialize_not_dir_path(tmp_path: Path) -> None:
    test_path = tmp_path / "test_file"
    test_path.touch()
    assert RootProvider.initialize(test_path) is None
    error = RootProvider.root_last_error()
    assert isinstance(error, ValueError)


def test_initialize_not_existing_dir(tmp_path: Path) -> None:
    test_path = tmp_path / "missing_dir"
    assert RootProvider.initialize(test_path) is None
    error = RootProvider.root_last_error()
    assert isinstance(error, ValueError)


def test_initialize_nutika(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    project_path = tmp_path / "project_dir"
    project_path.mkdir()
    nuitka_path = project_path / "nuitka_dir"
    nuitka_path.mkdir()
    compiled = SimpleNamespace(containing_dir=nuitka_path)
    module = sys.modules[RootProvider.__module__]
    monkeypatch.setitem(module.__dict__, "__compiled__", compiled)
    root = RootProvider.initialize(project_path)
    assert isinstance(root, CorePath)
    assert root == nuitka_path
    assert RootProvider.get_root_path() == nuitka_path
    assert RootProvider.root_last_error() is None


def test_initialize_pyinstaller(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    project_path = tmp_path / "project_dir"
    project_path.mkdir()
    pyinstaller_path = project_path / "pyinstaller_dir"
    pyinstaller_path.mkdir()
    executable = pyinstaller_path / "app.exe"
    module = sys.modules[RootProvider.__module__]
    monkeypatch.delitem(module.__dict__, "__compiled__", raising=False)
    monkeypatch.setattr(sys, "executable", str(executable))
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    root = RootProvider.initialize(project_path)
    assert isinstance(root, CorePath)
    assert root == pyinstaller_path
    assert RootProvider.get_root_path() == pyinstaller_path
    assert RootProvider.root_last_error() is None
