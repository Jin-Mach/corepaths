from pathlib import Path

from pytest import MonkeyPatch, raises

from corepaths.standard_paths.platforms.local_platforms import (
    _get_xdg_path,
    get_darwin_local,
    get_linux_local,
    get_windows_local,
)


def test_get_windows_local(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    result = get_windows_local()
    assert result is not None
    assert result.path == tmp_path
    assert result.config == tmp_path
    assert result.data == tmp_path
    assert result.cache == tmp_path
    assert result.logs == tmp_path


def test_get_windows_local_missing_env(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    result = get_windows_local()
    assert result is None


def test_get_windows_local_empty_env(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("LOCALAPPDATA", "")
    result = get_windows_local()
    assert result is None


def test_get_windows_local_relative_env(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("LOCALAPPDATA", "relative/path")
    result = get_windows_local()
    assert result is None


def test_get_darwin_local(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    result = get_darwin_local()
    assert result.path == tmp_path / "Library" / "Application Support"
    assert result.config == result.path
    assert result.data == result.path
    assert result.cache == tmp_path / "Library" / "Caches"
    assert result.logs == tmp_path / "Library" / "Logs"


def test_get_darwin_local_relative_home(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(Path, "home", lambda: Path("relative/home"))
    with raises(ValueError, match="Home directory must be an absolute path."):
        get_darwin_local()


def test_get_linux_local(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    for name in (
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
        "XDG_CACHE_HOME",
        "XDG_STATE_HOME",
    ):
        monkeypatch.delenv(name, raising=False)
    result = get_linux_local()
    assert result.path == tmp_path / ".local" / "share"
    assert result.config == tmp_path / ".config"
    assert result.data == tmp_path / ".local" / "share"
    assert result.cache == tmp_path / ".cache"
    assert result.logs == tmp_path / ".local" / "state"


def test_get_linux_local_relative_home(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(Path, "home", lambda: Path("relative/home"))
    with raises(ValueError, match="Home directory must be an absolute path."):
        get_linux_local()


def test_get_linux_local_xdg_paths(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    config = tmp_path / "xdg-config"
    data = tmp_path / "xdg-data"
    cache = tmp_path / "xdg-cache"
    state = tmp_path / "xdg-state"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    monkeypatch.setenv("XDG_DATA_HOME", str(data))
    monkeypatch.setenv("XDG_CACHE_HOME", str(cache))
    monkeypatch.setenv("XDG_STATE_HOME", str(state))
    result = get_linux_local()
    assert result.config == config
    assert result.data == data
    assert result.cache == cache
    assert result.logs == state
    assert result.path == data


def test_get_xdg_path_existing(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    expected = tmp_path / "custom"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(expected))
    result = _get_xdg_path("XDG_CONFIG_HOME", tmp_path)
    assert result == expected


def test_get_xdg_path_missing(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    result = _get_xdg_path("XDG_CONFIG_HOME", tmp_path)
    assert result == tmp_path


def test_get_xdg_path_empty(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", "")
    result = _get_xdg_path("XDG_CONFIG_HOME", tmp_path)
    assert result == tmp_path


def test_get_xdg_path_relative(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", "relative/path")
    result = _get_xdg_path("XDG_CONFIG_HOME", tmp_path)
    assert result == tmp_path
