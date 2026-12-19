from pathlib import Path

import pytest
from pytest import MonkeyPatch

from corepaths.paths.core_path import CorePath
from corepaths.standard_paths.paths_data import PathsData
from corepaths.standard_paths.providers import local_paths_provider
from corepaths.standard_paths.providers.local_paths_provider import _LocalPathsProvider


def test_getters_before_initialization(monkeypatch: MonkeyPatch) -> None:
    reset_local_paths_provider(monkeypatch)
    assert _LocalPathsProvider.is_valid() is False
    with pytest.raises(RuntimeError):
        _LocalPathsProvider.get_path()
    with pytest.raises(RuntimeError):
        _LocalPathsProvider.get_config()
    with pytest.raises(RuntimeError):
        _LocalPathsProvider.get_data()
    with pytest.raises(RuntimeError):
        _LocalPathsProvider.get_cache()
    with pytest.raises(RuntimeError):
        _LocalPathsProvider.get_logs()


def test_initialize_windows_create_sub_dirs(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "win32")
    paths_data = PathsData(
        path=CorePath(tmp_path / "windows"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: paths_data)
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: None)
    monkeypatch.setattr(local_paths_provider, "get_linux_local", lambda: None)
    initialized, error = _LocalPathsProvider.initialize("my_app", True)
    assert initialized is True
    assert error is None
    assert _LocalPathsProvider.is_valid() is True
    assert _LocalPathsProvider.get_path() == CorePath(tmp_path / "windows" / "my_app")
    assert _LocalPathsProvider.get_config() == CorePath(
        tmp_path / "config" / "my_app" / "config"
    )
    assert _LocalPathsProvider.get_data() == CorePath(
        tmp_path / "data" / "my_app" / "data"
    )
    assert _LocalPathsProvider.get_cache() == CorePath(
        tmp_path / "cache" / "my_app" / "cache"
    )
    assert _LocalPathsProvider.get_logs() == CorePath(
        tmp_path / "logs" / "my_app" / "logs"
    )
    assert _LocalPathsProvider.get_path().is_dir()
    assert _LocalPathsProvider.get_config().is_dir()
    assert _LocalPathsProvider.get_data().is_dir()
    assert _LocalPathsProvider.get_cache().is_dir()
    assert _LocalPathsProvider.get_logs().is_dir()


def test_initialize_darwin_without_create_sub_dirs(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "darwin")
    paths_data = PathsData(
        path=CorePath(tmp_path / "darwin"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: None)
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: paths_data)
    monkeypatch.setattr(local_paths_provider, "get_linux_local", lambda: None)
    initialized, error = _LocalPathsProvider.initialize("my_app", False)
    assert initialized is True
    assert error is None
    assert _LocalPathsProvider.is_valid() is True
    assert _LocalPathsProvider.get_path() == CorePath(tmp_path / "darwin" / "my_app")
    assert _LocalPathsProvider.get_path().is_dir()
    assert _LocalPathsProvider.get_config() == CorePath(tmp_path / "config" / "my_app")
    assert _LocalPathsProvider.get_data() == CorePath(tmp_path / "data" / "my_app")
    assert _LocalPathsProvider.get_cache() == CorePath(tmp_path / "cache" / "my_app")
    assert _LocalPathsProvider.get_logs() == CorePath(tmp_path / "logs" / "my_app")
    assert _LocalPathsProvider.get_config().exists() is False
    assert _LocalPathsProvider.get_data().exists() is False
    assert _LocalPathsProvider.get_cache().exists() is False
    assert _LocalPathsProvider.get_logs().exists() is False


def test_initialize_linux(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "linux")
    paths_data = PathsData(
        path=CorePath(tmp_path / "linux"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: None)
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: None)
    monkeypatch.setattr(local_paths_provider, "get_linux_local", lambda: paths_data)
    initialized, error = _LocalPathsProvider.initialize("my_app", True)
    assert initialized is True
    assert error is None
    assert _LocalPathsProvider.is_valid() is True
    assert _LocalPathsProvider.get_path() == CorePath(tmp_path / "linux" / "my_app")
    assert _LocalPathsProvider.get_config() == CorePath(
        tmp_path / "config" / "my_app" / "config"
    )
    assert _LocalPathsProvider.get_data() == CorePath(
        tmp_path / "data" / "my_app" / "data"
    )
    assert _LocalPathsProvider.get_cache() == CorePath(
        tmp_path / "cache" / "my_app" / "cache"
    )
    assert _LocalPathsProvider.get_logs() == CorePath(
        tmp_path / "logs" / "my_app" / "logs"
    )
    assert _LocalPathsProvider.get_path().is_dir()
    assert _LocalPathsProvider.get_config().is_dir()
    assert _LocalPathsProvider.get_data().is_dir()
    assert _LocalPathsProvider.get_cache().is_dir()
    assert _LocalPathsProvider.get_logs().is_dir()


def test_initialize_unsupported_platform(monkeypatch: MonkeyPatch) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "freebsd")
    initialized, error = _LocalPathsProvider.initialize("my_app", True)
    assert initialized is False
    assert isinstance(error, RuntimeError)
    assert str(error) == "Platform: freebsd is not supported"
    assert _LocalPathsProvider.is_valid() is False


def test_initialize_when_platform_data_is_none(
    monkeypatch: MonkeyPatch,
) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "win32")
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: None)
    initialized, error = _LocalPathsProvider.initialize("my_app", True)
    assert initialized is False
    assert isinstance(error, RuntimeError)
    assert str(error) == "Local paths data is not initialized"


def test_initialize_resets_state_after_failure(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "win32")
    invalid_path = tmp_path / "not_a_directory"
    invalid_path.write_text("file")
    paths_data = PathsData(
        path=CorePath(invalid_path),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: paths_data)
    initialized, error = _LocalPathsProvider.initialize("my_app", False)
    assert initialized is False
    assert isinstance(error, OSError)
    assert _LocalPathsProvider._PATH is None
    assert _LocalPathsProvider._CONFIG is None
    assert _LocalPathsProvider._DATA is None
    assert _LocalPathsProvider._CACHE is None
    assert _LocalPathsProvider._LOGS is None
    assert _LocalPathsProvider.is_valid() is False


def test_initialize_resets_state_when_sub_dir_creation_fails(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "win32")
    invalid_config_path = tmp_path / "config"
    invalid_config_path.write_text("file")
    paths_data = PathsData(
        path=CorePath(tmp_path / "windows"),
        config=CorePath(invalid_config_path),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: paths_data)
    initialized, error = _LocalPathsProvider.initialize("my_app", True)
    assert initialized is False
    assert isinstance(error, OSError)
    assert _LocalPathsProvider._PATH is None
    assert _LocalPathsProvider._CONFIG is None
    assert _LocalPathsProvider._DATA is None
    assert _LocalPathsProvider._CACHE is None
    assert _LocalPathsProvider._LOGS is None


def test_initialize_when_already_initialized(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "win32")
    paths_data = PathsData(
        path=CorePath(tmp_path / "windows"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: paths_data)
    initialized, error = _LocalPathsProvider.initialize("my_app", False)
    initialized_again, error_again = _LocalPathsProvider.initialize("other_app", False)
    assert initialized is True
    assert error is None
    assert initialized_again is False
    assert isinstance(error_again, RuntimeError)
    assert str(error_again) == "Local paths are already initialized"
    assert _LocalPathsProvider.get_path() == CorePath(tmp_path / "windows" / "my_app")


def test_is_valid_when_path_no_longer_exists(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "win32")
    paths_data = PathsData(
        path=CorePath(tmp_path / "windows"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: paths_data)
    initialized, error = _LocalPathsProvider.initialize("my_app", False)
    _LocalPathsProvider.get_path().rmdir()
    assert initialized is True
    assert error is None
    assert _LocalPathsProvider.is_valid() is False
    with pytest.raises(RuntimeError):
        _LocalPathsProvider.get_path()


def test_initialize_when_path_is_not_writable(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_paths_provider(monkeypatch)
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "win32")
    paths_data = PathsData(
        path=CorePath(tmp_path / "windows"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(local_paths_provider, "get_windows_local", lambda: paths_data)
    monkeypatch.setattr(CorePath, "is_writable", property(lambda self: False))
    initialized, error = _LocalPathsProvider.initialize("my_app", False)
    assert initialized is False
    assert isinstance(error, PermissionError)
    assert str(error) == "Local path is not writable"
    assert _LocalPathsProvider.is_valid() is False


def reset_local_paths_provider(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(_LocalPathsProvider, "_PATH", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CONFIG", None)
    monkeypatch.setattr(_LocalPathsProvider, "_DATA", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CACHE", None)
    monkeypatch.setattr(_LocalPathsProvider, "_LOGS", None)
