import os
from pathlib import Path

import pytest
from pytest import MonkeyPatch

from corepaths.paths.core_path import CorePath


def _fake_os_access(
    path: Path,
    state: int,
    expected_path: Path,
    expected_state: int,
    result: bool,
) -> bool:
    assert path == expected_path
    assert state == expected_state
    return result


@pytest.mark.parametrize(
    "path, create_path, expected",
    [
        ("existing_dir", True, True),
        ("existing_file", True, False),
        ("missing_dir", False, False),
    ],
    ids=[
        "existing_dir",
        "existing_file",
        "missing_dir",
    ],
)
def test_is_valid(tmp_path: Path, path: str, create_path: bool, expected: bool) -> None:
    test_path = CorePath(tmp_path) / path
    if create_path:
        if path == "existing_dir":
            test_path.mkdir(parents=True, exist_ok=True)
        elif path == "existing_file":
            test_path.touch()
    assert test_path.is_valid == expected


@pytest.mark.parametrize(
    "path, create_path, expected",
    [
        ("existing_dir", True, True),
        ("non_empty_dir", True, False),
        ("existing_file", True, False),
        ("missing_dir", False, False),
    ],
    ids=[
        "existing_dir",
        "non_empty_dir",
        "existing_file",
        "missing_dir",
    ],
)
def test_is_empty(tmp_path: Path, path: str, create_path: bool, expected: bool) -> None:
    test_path = CorePath(tmp_path) / path
    if create_path:
        if path == "existing_dir":
            test_path.mkdir(parents=True, exist_ok=True)
        elif path == "non_empty_dir":
            test_path.mkdir(parents=True, exist_ok=True)
            file_path = test_path / "existing_file"
            file_path.touch()
        elif path == "existing_file":
            test_path.touch()
    assert test_path.is_empty == expected


@pytest.mark.parametrize(
    "path, is_dir, expected",
    [
        ("readable_dir", True, True),
        ("readable_file", False, True),
        ("no_readable_dir", True, False),
        ("no_readable_file", False, False),
    ],
    ids=[
        "readable_dir",
        "readable_file",
        "no_readable_dir",
        "no_readable_file",
    ],
)
def test_is_readable(
    tmp_path: Path, monkeypatch: MonkeyPatch, path: str, is_dir: bool, expected: bool
) -> None:
    test_path = CorePath(tmp_path) / path
    if is_dir:
        test_path.mkdir()
    else:
        test_path.touch()
    monkeypatch.setattr(
        os,
        "access",
        lambda path_arg, state_arg: _fake_os_access(
            path_arg, state_arg, test_path, os.R_OK, expected
        ),
    )
    assert test_path.is_readable == expected


@pytest.mark.parametrize(
    "path, is_dir, expected",
    [
        ("readable_dir", True, True),
        ("readable_file", False, True),
        ("no_readable_dir", True, False),
        ("no_readable_file", False, False),
    ],
    ids=[
        "readable_dir",
        "readable_file",
        "no_readable_dir",
        "no_readable_file",
    ],
)
def test_is_writable(
    tmp_path: Path, monkeypatch: MonkeyPatch, path: str, is_dir: bool, expected: bool
) -> None:
    test_path = CorePath(tmp_path) / path
    if is_dir:
        test_path.mkdir()
    else:
        test_path.touch()
    monkeypatch.setattr(
        os,
        "access",
        lambda path_arg, state_arg: _fake_os_access(
            path_arg, state_arg, test_path, os.W_OK, expected
        ),
    )
    assert test_path.is_writable == expected
