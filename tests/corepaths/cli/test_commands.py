from pathlib import Path
from textwrap import dedent
from unittest.mock import Mock

import pytest
from pytest import CaptureFixture, MonkeyPatch

from corepaths import CorePath, RootProvider
from corepaths.cli.commands import check, info, main


def raise_error(_: CorePath) -> bool:
    raise AssertionError("is_empty must not be accessed")


def test_info(capsys: CaptureFixture[str]) -> None:
    info("0.1.0")
    captured = capsys.readouterr()
    assert "COREPATHS" in captured.out
    assert "version: 0.1.0" in captured.out
    assert "python:" in captured.out
    assert "platform:" in captured.out
    assert "architecture:" in captured.out
    assert "location:" in captured.out


@pytest.mark.parametrize(
    ("platform_type", "expected"),
    [
        ("win32", "Windows"),
        ("darwin", "macOS"),
        ("linux", "Linux"),
        ("freebsd", "Unknown"),
    ],
    ids=["windows", "macos", "linux", "unknown"],
)
def test_info_platform(
    monkeypatch: MonkeyPatch,
    capsys: CaptureFixture[str],
    platform_type: str,
    expected: str,
) -> None:
    monkeypatch.setattr("corepaths.cli.commands.sys.platform", platform_type)
    info("0.1.0")
    captured = capsys.readouterr()
    assert f"platform: {expected}" in captured.out


def test_check_ok(
    tmp_path: Path, monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]
) -> None:
    test_path = tmp_path / "test_dir"
    test_path.mkdir()
    core_path = CorePath(test_path)
    monkeypatch.setattr(RootProvider, "initialize", lambda _: (core_path, None))
    check()
    captured = capsys.readouterr()
    valid_capture = dedent(f"""\
        root: {test_path}
        valid: True
        empty: True
        readable: True
        writable: True
    """)
    assert captured.out == valid_capture


def test_check_path_cwd_error(
    monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]
) -> None:
    error = OSError("Unable to get current working directory")
    monkeypatch.setattr("corepaths.cli.commands.Path.cwd", Mock(side_effect=error))
    with pytest.raises(SystemExit) as exc_info:
        check()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    valid_capture = dedent(f"""\
        root: not initialized
        error: {error}
    """)
    assert captured.out == valid_capture


def test_check_initialize_error(
    monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]
) -> None:
    error = RuntimeError("Root path is initialized.")
    monkeypatch.setattr(RootProvider, "initialize", lambda _: (None, error))
    with pytest.raises(SystemExit) as exc_info:
        check()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    valid_capture = dedent(f"""\
        root: not initialized
        error: {error}
    """)
    assert captured.out == valid_capture


def test_check_is_not_valid(
    tmp_path: Path, monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]
) -> None:
    test_path = tmp_path / "test_dir"
    core_path = CorePath(test_path)
    is_valid = False
    monkeypatch.setattr(RootProvider, "initialize", lambda _: (core_path, None))
    with pytest.raises(SystemExit) as exc_info:
        check()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    valid_capture = dedent(f"""\
        root: {test_path}
        valid: {is_valid}
    """)
    assert captured.out == valid_capture


@pytest.mark.parametrize(
    ("is_readable", "is_empty", "is_writable", "empty_output"),
    [
        (True, True, True, "empty: True"),
        (True, False, True, "empty: False"),
        (True, True, False, "empty: True"),
        (False, None, False, "empty: unable to determine (permission denied)"),
        (False, None, True, "empty: unable to determine (permission denied)"),
    ],
    ids=[
        "readable-empty-writable",
        "readable-not-empty-writable",
        "readable-empty-not-writable",
        "not-readable-not-writable",
        "not-readable-writable",
    ],
)
def test_check_readable(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
    capsys: CaptureFixture[str],
    is_readable: bool,
    is_empty: bool | None,
    is_writable: bool,
    empty_output: str,
) -> None:
    test_path = tmp_path / "test_dir"
    test_path.mkdir()
    core_path = CorePath(test_path)
    monkeypatch.setattr(RootProvider, "initialize", lambda _: (core_path, None))
    monkeypatch.setattr(CorePath, "is_readable", property(lambda _: is_readable))
    monkeypatch.setattr(CorePath, "is_writable", property(lambda _: is_writable))
    if is_readable:
        monkeypatch.setattr(CorePath, "is_empty", property(lambda _: is_empty))
    else:
        monkeypatch.setattr(CorePath, "is_empty", property(raise_error))
    check()
    captured = capsys.readouterr()
    valid_capture = dedent(f"""\
        root: {test_path}
        valid: True
        {empty_output}
        readable: {is_readable}
        writable: {is_writable}
    """)
    assert captured.out == valid_capture


def test_main_help(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    monkeypatch.setattr("sys.argv", ["corepaths", "--help"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "usage:" in captured.out
    assert "info" in captured.out
    assert "check" in captured.out


def test_main_version(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    package = "corepaths"
    version = "0.1.0"
    monkeypatch.setattr("sys.argv", [package, "--version"])
    monkeypatch.setattr("corepaths.cli.commands.version", lambda _: version)
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert f"{package} {version}" == captured.out.strip()


def test_main_info(monkeypatch: MonkeyPatch) -> None:
    package_version = "0.1.0"
    called = []
    monkeypatch.setattr("sys.argv", ["corepaths", "info"])
    monkeypatch.setattr("corepaths.cli.commands.version", lambda _: package_version)
    monkeypatch.setattr(
        "corepaths.cli.commands.info", lambda version: called.append(version)
    )
    main()
    assert called == [package_version]


def test_main_check(monkeypatch: MonkeyPatch) -> None:
    called = []
    monkeypatch.setattr("sys.argv", ["corepaths", "check"])
    monkeypatch.setattr("corepaths.cli.commands.check", lambda: called.append(True))
    main()
    assert called == [True]


def test_main_no_command(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    monkeypatch.setattr("sys.argv", ["corepaths"])
    main()
    captured = capsys.readouterr()
    assert "usage:" in captured.out
    assert "info" in captured.out
    assert "check" in captured.out
