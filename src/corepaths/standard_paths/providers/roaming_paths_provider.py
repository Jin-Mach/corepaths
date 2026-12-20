import sys

from corepaths.paths.core_path import CorePath
from corepaths.standard_paths.paths_data import PathsData
from corepaths.standard_paths.platforms.roaming_platforms import get_windows_roaming


class _RoamingPathsProvider:
    """Provide Windows-specific paths for a roaming application."""

    _PATH: CorePath | None = None
    _CONFIG: CorePath | None = None
    _DATA: CorePath | None = None
    _CACHE: CorePath | None = None
    _LOGS: CorePath | None = None
    _CREATE_SUBDIRS: bool = False

    @classmethod
    def initialize(
        cls, dir_name: str, create_sub_dirs: bool
    ) -> tuple[bool, Exception | None]:
        """Initialize roaming paths for an application."""
        try:
            if cls._PATH is not None and cls.is_valid():
                return False, RuntimeError("Roaming paths are already initialized")
            cls._reset()
            cls._CREATE_SUBDIRS = create_sub_dirs
            path, paths_data = cls._set_path(dir_name)
            if not path.is_valid:
                raise RuntimeError("Roaming path is not valid")
            if not path.is_writable:
                raise PermissionError("Roaming path is not writable")
            cls._set_paths(paths_data, dir_name, create_sub_dirs)
            return True, None
        except Exception as e:
            cls._reset()
            return False, e

    @classmethod
    def is_valid(cls) -> bool:
        """Check whether the roaming application paths are initialized and valid."""
        valid = cls._PATH is not None and cls._PATH.is_valid
        if cls._CREATE_SUBDIRS:
            dirs_valid = True
            for path in (cls._CONFIG, cls._DATA, cls._CACHE, cls._LOGS):
                if path is None or not path.is_valid:
                    dirs_valid = False
                    break
            valid = valid and dirs_valid
        return valid

    @classmethod
    def get_path(cls) -> CorePath:
        """Get the initialized roaming application path."""
        path = cls._PATH
        if path is None or not path.is_valid:
            raise RuntimeError("Roaming path is not initialized.")
        return path

    @classmethod
    def get_config(cls) -> CorePath:
        """Get the initialized roaming configuration path."""
        config = cls._CONFIG
        if config is None:
            raise RuntimeError("Roaming config is not initialized.")
        return config

    @classmethod
    def get_data(cls) -> CorePath:
        """Get the initialized roaming data path."""
        data = cls._DATA
        if data is None:
            raise RuntimeError("Roaming data is not initialized.")
        return data

    @classmethod
    def get_cache(cls) -> CorePath:
        """Get the initialized roaming cache path."""
        cache = cls._CACHE
        if cache is None:
            raise RuntimeError("Roaming cache is not initialized.")
        return cache

    @classmethod
    def get_logs(cls) -> CorePath:
        """Get the initialized roaming logs path."""
        logs = cls._LOGS
        if logs is None:
            raise RuntimeError("Roaming logs are not initialized.")
        return logs

    @classmethod
    def _set_path(cls, dir_name: str) -> tuple[CorePath, PathsData]:
        platform = cls._get_platform()
        if not cls._is_platform_valid(platform):
            raise RuntimeError(f"Platform: {platform} is not supported")
        paths_data = get_windows_roaming()
        if paths_data is None:
            raise RuntimeError("Roaming paths data is not initialized")
        cls._PATH = paths_data.path / dir_name
        cls._PATH.mkdir(parents=True, exist_ok=True)
        return cls._PATH, paths_data

    @classmethod
    def _set_paths(
        cls, paths_data: PathsData, dir_name: str, create_sub_dirs: bool
    ) -> None:
        cls._CONFIG = paths_data.config / dir_name
        cls._DATA = paths_data.data / dir_name
        cls._CACHE = paths_data.cache / dir_name
        cls._LOGS = paths_data.logs / dir_name
        if create_sub_dirs:
            cls._CONFIG = cls._CONFIG / "config"
            cls._DATA = cls._DATA / "data"
            cls._CACHE = cls._CACHE / "cache"
            cls._LOGS = cls._LOGS / "logs"
            for path in (cls._CONFIG, cls._DATA, cls._CACHE, cls._LOGS):
                path.mkdir(parents=True, exist_ok=True)

    @classmethod
    def _reset(cls) -> None:
        cls._PATH = None
        cls._CONFIG = None
        cls._DATA = None
        cls._CACHE = None
        cls._LOGS = None
        cls._CREATE_SUBDIRS = False

    @staticmethod
    def _get_platform() -> str:
        return sys.platform

    @staticmethod
    def _is_platform_valid(platform: str) -> bool:
        return platform == "win32"
