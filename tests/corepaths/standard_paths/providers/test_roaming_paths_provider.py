from pathlib import Path

import pytest
from pytest import MonkeyPatch

from corepaths.paths.core_path import CorePath
from corepaths.standard_paths.local_provider import LocalProvider
from corepaths.standard_paths.paths_data import PathsData
from corepaths.standard_paths.providers import local_paths_provider
from corepaths.standard_paths.providers.local_paths_provider import _LocalPathsProvider
from corepaths.standard_paths.providers.roaming_paths_provider import (
    _RoamingPathsProvider,
)


def test_getters_before_initialization(monkeypatch: MonkeyPatch) -> None:
    reset_roaming_paths_provider(monkeypatch)
    assert _RoamingPathsProvider.is_valid() is False
    with pytest.raises(RuntimeError):
        _RoamingPathsProvider.get_path()
    with pytest.raises(RuntimeError):
        _RoamingPathsProvider.get_config()
    with pytest.raises(RuntimeError):
        _RoamingPathsProvider.get_data()
    with pytest.raises(RuntimeError):
        _RoamingPathsProvider.get_cache()
    with pytest.raises(RuntimeError):
        _RoamingPathsProvider.get_logs()


def test_initialize_windows_with_create_sub_dirs(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    monkeypatch.setenv("APPDATA", str(roaming_path))
    initialized, error = _RoamingPathsProvider.initialize("my_app", True)
    assert initialized is True
    assert error is None
    assert _RoamingPathsProvider.is_valid() is True
    assert _RoamingPathsProvider.get_path() == CorePath(roaming_path / "my_app")
    assert _RoamingPathsProvider.get_config() == CorePath(
        roaming_path / "my_app" / "config"
    )
    assert _RoamingPathsProvider.get_data() == CorePath(
        roaming_path / "my_app" / "data"
    )
    assert _RoamingPathsProvider.get_cache() == CorePath(
        roaming_path / "my_app" / "cache"
    )
    assert _RoamingPathsProvider.get_logs() == CorePath(
        roaming_path / "my_app" / "logs"
    )
    assert _RoamingPathsProvider.get_path().is_dir()
    assert _RoamingPathsProvider.get_config().is_dir()
    assert _RoamingPathsProvider.get_data().is_dir()
    assert _RoamingPathsProvider.get_cache().is_dir()
    assert _RoamingPathsProvider.get_logs().is_dir()


@pytest.mark.parametrize("platform", ["darwin", "linux", "freebsd"])
def test_initialize_unsupported_platform(
    monkeypatch: MonkeyPatch, platform: str
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: platform)
    initialized, error = _RoamingPathsProvider.initialize("my_app", True)
    assert initialized is False
    assert isinstance(error, RuntimeError)
    assert str(error) == f"Platform: {platform} is not supported"
    assert _RoamingPathsProvider.is_valid() is False


@pytest.mark.parametrize("app_data", [None, "relative/path"])
def test_initialize_when_roaming_path_is_missing_or_invalid(
    monkeypatch: MonkeyPatch, app_data: str | None
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    if app_data is None:
        monkeypatch.delenv("APPDATA", raising=False)
    else:
        monkeypatch.setenv("APPDATA", app_data)
    initialized, error = _RoamingPathsProvider.initialize("my_app", False)
    assert initialized is False
    assert isinstance(error, RuntimeError)
    assert str(error) == "Roaming paths data is not initialized"
    assert _RoamingPathsProvider.is_valid() is False


def test_initialize_when_roaming_path_is_not_a_directory(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    roaming_path.write_text("not a directory")
    monkeypatch.setenv("APPDATA", str(roaming_path))
    initialized, error = _RoamingPathsProvider.initialize("my_app", False)
    assert initialized is False
    assert isinstance(error, OSError)
    assert _RoamingPathsProvider._PATH is None
    assert _RoamingPathsProvider._CONFIG is None
    assert _RoamingPathsProvider._DATA is None
    assert _RoamingPathsProvider._CACHE is None
    assert _RoamingPathsProvider._LOGS is None
    assert _RoamingPathsProvider.is_valid() is False


def test_initialize_resets_state_when_sub_dir_creation_fails(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    config_path = roaming_path / "my_app" / "config"
    config_path.parent.mkdir(parents=True)
    config_path.write_text("file")
    monkeypatch.setenv("APPDATA", str(roaming_path))
    initialized, error = _RoamingPathsProvider.initialize("my_app", True)
    assert initialized is False
    assert isinstance(error, OSError)
    assert _RoamingPathsProvider._PATH is None
    assert _RoamingPathsProvider._CONFIG is None
    assert _RoamingPathsProvider._DATA is None
    assert _RoamingPathsProvider._CACHE is None
    assert _RoamingPathsProvider._LOGS is None
    assert _RoamingPathsProvider._CREATE_SUBDIRS is False
    assert _RoamingPathsProvider.is_valid() is False


def test_initialize_without_create_sub_dirs(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    monkeypatch.setenv("APPDATA", str(roaming_path))
    initialized, error = _RoamingPathsProvider.initialize("my_app", False)
    assert initialized is True
    assert error is None
    assert _RoamingPathsProvider.is_valid() is True
    assert _RoamingPathsProvider.get_path().is_dir()
    assert _RoamingPathsProvider.get_config() == _RoamingPathsProvider.get_path()
    assert _RoamingPathsProvider.get_data() == _RoamingPathsProvider.get_path()
    assert _RoamingPathsProvider.get_cache() == _RoamingPathsProvider.get_path()
    assert _RoamingPathsProvider.get_logs() == _RoamingPathsProvider.get_path()


def test_initialize_when_already_initialized(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    initialized, error = _RoamingPathsProvider.initialize("my_app", False)
    initialized_again, error_again = _RoamingPathsProvider.initialize(
        "other_app", False
    )
    assert initialized is True
    assert error is None
    assert initialized_again is False
    assert isinstance(error_again, RuntimeError)
    assert str(error_again) == "Roaming paths are already initialized"
    assert _RoamingPathsProvider.get_path() == CorePath(tmp_path / "roaming" / "my_app")


def test_is_valid_when_path_no_longer_exists(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    initialized, error = _RoamingPathsProvider.initialize("my_app", False)
    _RoamingPathsProvider.get_path().rmdir()
    assert initialized is True
    assert error is None
    assert _RoamingPathsProvider.is_valid() is False
    with pytest.raises(RuntimeError):
        _RoamingPathsProvider.get_path()


def test_initialize_when_path_is_not_writable(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    monkeypatch.setattr(CorePath, "is_writable", property(lambda self: False))
    initialized, error = _RoamingPathsProvider.initialize("my_app", False)
    assert initialized is False
    assert isinstance(error, PermissionError)
    assert str(error) == "Roaming path is not writable"
    assert _RoamingPathsProvider.is_valid() is False


def test_roaming_failure_does_not_change_local_provider_state(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_roaming_paths_provider(monkeypatch)
    reset_local_provider(monkeypatch)
    local_paths = PathsData(
        path=CorePath(tmp_path / "local"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "darwin")
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: local_paths)
    local_initialized, local_error = LocalProvider.initialize("local_app")
    local_state = LocalProvider.get_paths()
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "linux")
    roaming_initialized, roaming_error = _RoamingPathsProvider.initialize(
        "roaming_app", False
    )
    assert local_initialized is True
    assert local_error is None
    assert roaming_initialized is False
    assert isinstance(roaming_error, RuntimeError)
    assert LocalProvider.is_valid() is True
    assert LocalProvider.get_paths() == local_state
    assert _RoamingPathsProvider.is_valid() is False
    assert not hasattr(_RoamingPathsProvider, "_LOCK")


def reset_roaming_paths_provider(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(_RoamingPathsProvider, "_PATH", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_CONFIG", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_DATA", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_CACHE", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_LOGS", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_CREATE_SUBDIRS", False)


def reset_local_provider(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(LocalProvider, "_PATHS", None)
    monkeypatch.setattr(_LocalPathsProvider, "_PATH", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CONFIG", None)
    monkeypatch.setattr(_LocalPathsProvider, "_DATA", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CACHE", None)
    monkeypatch.setattr(_LocalPathsProvider, "_LOGS", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CREATE_SUBDIRS", False)
