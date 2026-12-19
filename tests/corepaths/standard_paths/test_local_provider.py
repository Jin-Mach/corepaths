from pathlib import Path

import pytest
from pytest import MonkeyPatch

from corepaths.paths.core_path import CorePath
from corepaths.standard_paths.local_provider import LocalProvider
from corepaths.standard_paths.paths_data import PathsData
from corepaths.standard_paths.providers import local_paths_provider
from corepaths.standard_paths.providers.local_paths_provider import _LocalPathsProvider


def test_get_paths_before_initialization(monkeypatch: MonkeyPatch) -> None:
    reset_local_provider(monkeypatch)
    assert LocalProvider.is_valid() is False
    with pytest.raises(RuntimeError):
        LocalProvider.get_paths()


def test_get_paths_after_root_directory_removed(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_provider(monkeypatch)
    paths_data = PathsData(
        path=CorePath(tmp_path / "darwin"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "darwin")
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: paths_data)
    initialized, error = LocalProvider.initialize("my_app")
    assert initialized is True
    assert error is None
    LocalProvider.get_paths().path.rmdir()
    with pytest.raises(RuntimeError):
        LocalProvider.get_paths()


def test_initialize_successfully_and_pass_create_sub_dirs(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_provider(monkeypatch)
    paths_data = PathsData(
        path=CorePath(tmp_path / "darwin"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "darwin")
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: paths_data)
    initialized, error = LocalProvider.initialize("my_app", True)
    assert initialized is True
    assert error is None
    assert LocalProvider.get_paths() == PathsData(
        path=CorePath(tmp_path / "darwin" / "my_app"),
        config=CorePath(tmp_path / "config" / "my_app" / "config"),
        data=CorePath(tmp_path / "data" / "my_app" / "data"),
        cache=CorePath(tmp_path / "cache" / "my_app" / "cache"),
        logs=CorePath(tmp_path / "logs" / "my_app" / "logs"),
    )
    assert LocalProvider.get_paths().config.is_dir()
    assert LocalProvider.get_paths().data.is_dir()
    assert LocalProvider.get_paths().cache.is_dir()
    assert LocalProvider.get_paths().logs.is_dir()
    assert LocalProvider.is_valid() is True


def test_initialize_with_spaces_in_dir_name(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_provider(monkeypatch)
    paths_data = PathsData(
        path=CorePath(tmp_path / "darwin"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "darwin")
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: paths_data)
    initialized, error = LocalProvider.initialize("My App", False)
    assert initialized is True
    assert error is None
    assert LocalProvider.get_paths().path.name == "My App"


@pytest.mark.parametrize(
    ("dir_name", "expected"),
    [
        (" MyApp ", "MyApp"),
        (" My App ", "My App"),
    ],
)
def test_initialize_strips_dir_name(
    monkeypatch: MonkeyPatch, tmp_path: Path, dir_name: str, expected: str
) -> None:
    reset_local_provider(monkeypatch)
    paths_data = PathsData(
        path=CorePath(tmp_path / "darwin"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "darwin")
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: paths_data)
    initialized, error = LocalProvider.initialize(dir_name)
    assert initialized is True
    assert error is None
    assert LocalProvider.get_paths().path.name == expected


def test_initialize_with_non_string_dir_name(monkeypatch: MonkeyPatch) -> None:
    reset_local_provider(monkeypatch)
    initialized, error = LocalProvider.initialize(123, False)
    assert initialized is False
    assert isinstance(error, TypeError)


def test_initialize_with_invalid_dir_name(monkeypatch: MonkeyPatch) -> None:
    reset_local_provider(monkeypatch)
    initialized, error = LocalProvider.initialize("my/app", False)
    assert initialized is False
    assert isinstance(error, ValueError)


@pytest.mark.parametrize(
    "dir_name",
    [
        "CON",
        "PRN",
        "AUX",
        "NUL",
        "COM1",
        "COM9",
        "LPT1",
        "LPT9",
        "con",
        "Com1",
        "Lpt9",
        "CON.txt",
    ],
)
def test_initialize_with_reserved_dir_name(
    monkeypatch: MonkeyPatch, dir_name: str
) -> None:
    reset_local_provider(monkeypatch)
    initialized, error = LocalProvider.initialize(dir_name)
    assert initialized is False
    assert isinstance(error, ValueError)


def test_initialize_with_non_bool_create_sub_dirs(monkeypatch: MonkeyPatch) -> None:
    reset_local_provider(monkeypatch)
    initialized, error = LocalProvider.initialize("my_app", 1)
    assert initialized is False
    assert isinstance(error, TypeError)


def test_initialize_when_already_initialized(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_provider(monkeypatch)
    path = CorePath(tmp_path / "my_app")
    path.mkdir()
    paths_data = PathsData(
        path=path,
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(tmp_path / "cache"),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(_LocalPathsProvider, "initialize", lambda *args: (True, None))
    monkeypatch.setattr(_LocalPathsProvider, "is_valid", lambda *args: True)
    monkeypatch.setattr(_LocalPathsProvider, "get_path", lambda: paths_data.path)
    monkeypatch.setattr(_LocalPathsProvider, "get_config", lambda: paths_data.config)
    monkeypatch.setattr(_LocalPathsProvider, "get_data", lambda: paths_data.data)
    monkeypatch.setattr(_LocalPathsProvider, "get_cache", lambda: paths_data.cache)
    monkeypatch.setattr(_LocalPathsProvider, "get_logs", lambda: paths_data.logs)
    initialized, error = LocalProvider.initialize("my_app")
    initialized_again, error_again = LocalProvider.initialize("other_app")
    assert initialized is True
    assert error is None
    assert initialized_again is False
    assert isinstance(error_again, RuntimeError)
    assert LocalProvider.get_paths() == paths_data


def test_initialize_resets_state_after_internal_failure(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_provider(monkeypatch)
    internal_path = CorePath(tmp_path / "internal")
    error = RuntimeError("initialization failed")
    monkeypatch.setattr(_LocalPathsProvider, "_PATH", internal_path)
    monkeypatch.setattr(_LocalPathsProvider, "_CONFIG", internal_path)
    monkeypatch.setattr(_LocalPathsProvider, "_DATA", internal_path)
    monkeypatch.setattr(_LocalPathsProvider, "_CACHE", internal_path)
    monkeypatch.setattr(_LocalPathsProvider, "_LOGS", internal_path)
    monkeypatch.setattr(_LocalPathsProvider, "initialize", lambda *args: (False, error))
    initialized, returned_error = LocalProvider.initialize("my_app")
    assert initialized is False
    assert returned_error is error
    assert LocalProvider._PATHS is None
    assert _LocalPathsProvider._PATH is None
    assert _LocalPathsProvider._CONFIG is None
    assert _LocalPathsProvider._DATA is None
    assert _LocalPathsProvider._CACHE is None
    assert _LocalPathsProvider._LOGS is None


def test_initialize_resets_state_after_mkdir_failure(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    reset_local_provider(monkeypatch)
    cache_path = tmp_path / "cache"
    cache_path.write_text("block mkdir")
    paths_data = PathsData(
        path=CorePath(tmp_path / "darwin"),
        config=CorePath(tmp_path / "config"),
        data=CorePath(tmp_path / "data"),
        cache=CorePath(cache_path),
        logs=CorePath(tmp_path / "logs"),
    )
    monkeypatch.setattr(_LocalPathsProvider, "_get_platform", lambda: "darwin")
    monkeypatch.setattr(local_paths_provider, "get_darwin_local", lambda: paths_data)
    initialized, error = LocalProvider.initialize("my_app", True)
    assert initialized is False
    assert isinstance(error, OSError)
    assert LocalProvider._PATHS is None
    assert _LocalPathsProvider._PATH is None
    assert _LocalPathsProvider._CONFIG is None
    assert _LocalPathsProvider._DATA is None
    assert _LocalPathsProvider._CACHE is None
    assert _LocalPathsProvider._LOGS is None


def reset_local_provider(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(LocalProvider, "_PATHS", None)
    monkeypatch.setattr(_LocalPathsProvider, "_PATH", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CONFIG", None)
    monkeypatch.setattr(_LocalPathsProvider, "_DATA", None)
    monkeypatch.setattr(_LocalPathsProvider, "_CACHE", None)
    monkeypatch.setattr(_LocalPathsProvider, "_LOGS", None)
