from pathlib import Path

import pytest
from pytest import MonkeyPatch

from corepaths import RoamingProvider
from corepaths.paths.core_path import CorePath
from corepaths.standard_paths.local_provider import LocalProvider
from corepaths.standard_paths.paths_data import PathsData
from corepaths.standard_paths.providers import local_paths_provider
from corepaths.standard_paths.providers.local_paths_provider import _LocalPathsProvider
from corepaths.standard_paths.providers.roaming_paths_provider import (
    _RoamingPathsProvider,
)


def test_get_paths_before_initialization(monkeypatch: MonkeyPatch) -> None:
    reset_providers(monkeypatch)
    assert RoamingProvider.is_valid() is False
    with pytest.raises(RuntimeError):
        RoamingProvider.get_paths()


def test_initialize_successfully_and_create_sub_dirs(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_providers(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    monkeypatch.setenv("APPDATA", str(roaming_path))
    initialized, error = RoamingProvider.initialize("my_app", create_sub_dirs=True)
    assert initialized is True
    assert error is None
    assert RoamingProvider.get_paths() == PathsData(
        path=CorePath(roaming_path / "my_app"),
        config=CorePath(roaming_path / "my_app" / "config"),
        data=CorePath(roaming_path / "my_app" / "data"),
        cache=CorePath(roaming_path / "my_app" / "cache"),
        logs=CorePath(roaming_path / "my_app" / "logs"),
    )
    assert RoamingProvider.get_paths().config.is_dir()
    assert RoamingProvider.get_paths().data.is_dir()
    assert RoamingProvider.get_paths().cache.is_dir()
    assert RoamingProvider.get_paths().logs.is_dir()
    assert RoamingProvider.is_valid() is True


@pytest.mark.parametrize("platform", ["darwin", "linux", "freebsd"])
def test_initialize_on_unsupported_platform(
    monkeypatch: MonkeyPatch, platform: str
) -> None:
    reset_providers(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: platform)
    initialized, error = RoamingProvider.initialize("my_app")
    assert initialized is False
    assert isinstance(error, RuntimeError)
    assert str(error) == f"Platform: {platform} is not supported"
    assert RoamingProvider.is_valid() is False
    assert _RoamingPathsProvider._PATH is None


def test_initialize_without_create_sub_dirs(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_providers(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    monkeypatch.setenv("APPDATA", str(roaming_path))
    initialized, error = RoamingProvider.initialize("my_app")
    assert initialized is True
    assert error is None
    paths = RoamingProvider.get_paths()
    assert paths.path == CorePath(roaming_path / "my_app")
    assert paths.config == paths.path
    assert paths.data == paths.path
    assert paths.cache == paths.path
    assert paths.logs == paths.path
    assert RoamingProvider.is_valid() is True


def test_get_paths_after_root_directory_removed(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_providers(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    initialized, error = RoamingProvider.initialize("my_app")
    RoamingProvider.get_paths().path.rmdir()
    assert initialized is True
    assert error is None
    assert RoamingProvider.is_valid() is False
    with pytest.raises(RuntimeError):
        RoamingProvider.get_paths()


def test_initialize_when_already_initialized(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_providers(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    initialized, error = RoamingProvider.initialize("my_app")
    initialized_again, error_again = RoamingProvider.initialize("other_app")
    assert initialized is True
    assert error is None
    assert initialized_again is False
    assert isinstance(error_again, RuntimeError)
    assert str(error_again) == "Roaming paths are already initialized"
    assert RoamingProvider.get_paths().path == CorePath(tmp_path / "roaming" / "my_app")


def test_initialize_resets_state_after_failure(
    monkeypatch: MonkeyPatch,
) -> None:
    reset_providers(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    monkeypatch.delenv("APPDATA", raising=False)
    initialized, error = RoamingProvider.initialize("my_app")
    assert initialized is False
    assert isinstance(error, RuntimeError)
    assert RoamingProvider._PATHS is None
    assert _RoamingPathsProvider._PATH is None
    assert _RoamingPathsProvider._CONFIG is None
    assert _RoamingPathsProvider._DATA is None
    assert _RoamingPathsProvider._CACHE is None
    assert _RoamingPathsProvider._LOGS is None
    assert RoamingProvider.is_valid() is False


def test_initialize_when_sub_dir_creation_fails_resets_state(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_providers(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    config_path = roaming_path / "my_app" / "config"
    config_path.parent.mkdir(parents=True)
    config_path.write_text("file")
    monkeypatch.setenv("APPDATA", str(roaming_path))
    initialized, error = RoamingProvider.initialize("my_app", create_sub_dirs=True)
    assert initialized is False
    assert isinstance(error, OSError)
    assert RoamingProvider._PATHS is None
    assert _RoamingPathsProvider._PATH is None
    assert _RoamingPathsProvider._CONFIG is None
    assert _RoamingPathsProvider._DATA is None
    assert _RoamingPathsProvider._CACHE is None
    assert _RoamingPathsProvider._LOGS is None
    assert RoamingProvider.is_valid() is False


@pytest.mark.parametrize(
    ("dir_name", "create_sub_dirs", "error_type"),
    [
        (123, False, TypeError),
        ("my/app", False, ValueError),
        ("CON.txt", False, ValueError),
        ("my_app", 1, TypeError),
    ],
)
def test_initialize_rejects_invalid_arguments(
    monkeypatch: MonkeyPatch,
    dir_name: str,
    create_sub_dirs: bool,
    error_type: type[Exception],
) -> None:
    reset_providers(monkeypatch)
    initialized, error = RoamingProvider.initialize(dir_name, create_sub_dirs)
    assert initialized is False
    assert isinstance(error, error_type)
    assert RoamingProvider.is_valid() is False


def test_initialize_strips_dir_name(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    reset_providers(monkeypatch)
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    monkeypatch.setenv("APPDATA", str(roaming_path))
    initialized, error = RoamingProvider.initialize(" My App ")
    assert initialized is True
    assert error is None
    assert RoamingProvider.get_paths().path == CorePath(roaming_path / "My App")


def test_roaming_and_local_providers_keep_independent_state(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_providers(monkeypatch)
    local_paths = PathsData(
        path=CorePath(tmp_path / "local"),
        config=CorePath(tmp_path / "local_config"),
        data=CorePath(tmp_path / "local_data"),
        cache=CorePath(tmp_path / "local_cache"),
        logs=CorePath(tmp_path / "local_logs"),
    )
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "darwin")
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: local_paths)
    local_initialized, local_error = LocalProvider.initialize("local_app")
    local_state = LocalProvider.get_paths()
    monkeypatch.setattr(_RoamingPathsProvider, "_get_platform", lambda: "win32")
    roaming_path = tmp_path / "roaming"
    monkeypatch.setenv("APPDATA", str(roaming_path))
    roaming_initialized, roaming_error = RoamingProvider.initialize("roaming_app")
    assert local_initialized is True
    assert local_error is None
    assert roaming_initialized is True
    assert roaming_error is None
    assert LocalProvider.is_valid() is True
    assert RoamingProvider.is_valid() is True
    assert LocalProvider.get_paths() == local_state
    assert RoamingProvider.get_paths().path == CorePath(roaming_path / "roaming_app")
    assert RoamingProvider._PATHS is not LocalProvider._PATHS
    assert RoamingProvider._LOCK is not LocalProvider._LOCK


def test_roaming_failure_does_not_change_local_provider_state(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_providers(monkeypatch)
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
    roaming_initialized, roaming_error = RoamingProvider.initialize("roaming_app")
    assert local_initialized is True
    assert local_error is None
    assert roaming_initialized is False
    assert isinstance(roaming_error, RuntimeError)
    assert LocalProvider.is_valid() is True
    assert LocalProvider.get_paths() == local_state
    assert RoamingProvider.is_valid() is False


def reset_providers(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(LocalProvider, "_PATHS", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_PATH", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_CONFIG", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_DATA", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_CACHE", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_LOGS", None)
    monkeypatch.setattr(_RoamingPathsProvider, "_CREATE_SUBDIRS", False)
    monkeypatch.setattr(RoamingProvider, "_PATHS", None)
    monkeypatch.setattr(_LocalPathsProvider, "_PATH", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CONFIG", None)
    monkeypatch.setattr(_LocalPathsProvider, "_DATA", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CACHE", None)
    monkeypatch.setattr(_LocalPathsProvider, "_LOGS", None)
