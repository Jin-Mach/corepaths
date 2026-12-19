import os
from pathlib import Path

from corepaths.paths.core_path import CorePath
from corepaths.standard_paths.paths_data import PathsData


def get_windows_local() -> PathsData | None:
    """Get the standard local paths from the Windows local app data directory.

    Returns:
        PathsData if LOCALAPPDATA is an absolute path, or None otherwise.
    """
    app_data = os.environ.get("LOCALAPPDATA")
    if not app_data:
        return None
    app_data = Path(app_data)
    if not app_data.is_absolute():
        return None
    return PathsData(
        path=CorePath(app_data),
        config=CorePath(app_data),
        data=CorePath(app_data),
        cache=CorePath(app_data),
        logs=CorePath(app_data),
    )


def get_darwin_local() -> PathsData:
    """Get the standard local paths for macOS."""
    home = Path.home()
    if not home.is_absolute():
        raise ValueError("Home directory must be an absolute path.")
    application_support = home / "Library" / "Application Support"
    cache = home / "Library" / "Caches"
    logs = home / "Library" / "Logs"
    return PathsData(
        path=CorePath(application_support),
        config=CorePath(application_support),
        data=CorePath(application_support),
        cache=CorePath(cache),
        logs=CorePath(logs),
    )


def get_linux_local() -> PathsData:
    """Get the standard local paths for Linux using XDG base directories."""
    home = Path.home()
    if not home.is_absolute():
        raise ValueError("Home directory must be an absolute path.")
    config = _get_xdg_path("XDG_CONFIG_HOME", home / ".config")
    data = _get_xdg_path("XDG_DATA_HOME", home / ".local" / "share")
    cache = _get_xdg_path("XDG_CACHE_HOME", home / ".cache")
    logs = _get_xdg_path("XDG_STATE_HOME", home / ".local" / "state")
    return PathsData(
        path=CorePath(data),
        config=CorePath(config),
        data=CorePath(data),
        cache=CorePath(cache),
        logs=CorePath(logs),
    )


def _get_xdg_path(env_name: str, default: Path) -> Path:
    value = os.environ.get(env_name)
    if not value:
        return default
    path = Path(value)
    return path if path.is_absolute() else default
