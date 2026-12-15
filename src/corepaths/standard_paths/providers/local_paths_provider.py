import sys

from corepaths.paths.core_path import CorePath
from corepaths.standard_paths.platforms.local_platforms import (
    get_darwin_local,
    get_linux_local,
    get_windows_local,
)


class LocalPathsProvider:
    _PATH: CorePath | None = None
    _CONFIG: CorePath | None = None
    _DATA: CorePath | None = None
    _CACHE: CorePath | None = None
    _LOGS: CorePath | None = None

    @classmethod
    def initialize(
        cls, dir_name: str, create_sub_dirs: bool
    ) -> tuple[bool, Exception | None]:
        try:
            if cls._PATH is not None:
                return False, RuntimeError("Local paths are already initialized")
            cls._reset()
            path = cls._set_path(dir_name)
            if not path.is_valid:
                raise RuntimeError("Local path is not valid")
            cls._set_paths(path, create_sub_dirs)
            return True, None
        except Exception as e:
            cls._reset()
            return False, e

    @classmethod
    def is_valid(cls) -> bool:
        return cls._PATH is not None and cls._PATH.is_valid

    @classmethod
    def get_path(cls) -> CorePath:
        path = cls._PATH
        if path is None or not path.is_valid:
            raise RuntimeError("Local path is not initialized.")
        return path

    @classmethod
    def get_config(cls) -> CorePath:
        config = cls._CONFIG
        if config is None:
            raise RuntimeError("Local config is not initialized.")
        return config

    @classmethod
    def get_data(cls) -> CorePath:
        data = cls._DATA
        if data is None:
            raise RuntimeError("Local data is not initialized.")
        return data

    @classmethod
    def get_cache(cls) -> CorePath:
        cache = cls._CACHE
        if cache is None:
            raise RuntimeError("Local cache is not initialized.")
        return cache

    @classmethod
    def get_logs(cls) -> CorePath:
        logs = cls._LOGS
        if logs is None:
            raise RuntimeError("Local logs is not initialized.")
        return logs

    @classmethod
    def _set_path(cls, dir_name: str) -> CorePath:
        platform = LocalPathsProvider._get_platform()
        if not LocalPathsProvider._is_platform_valid(platform):
            raise RuntimeError(f"Platform: {platform} is not supported")
        if platform == "win32":
            local_path = get_windows_local()
        elif platform == "darwin":
            local_path = get_darwin_local()
        else:
            local_path = get_linux_local()
        cls._PATH = local_path / dir_name
        cls._PATH.mkdir(parents=True, exist_ok=True)
        return cls._PATH

    @classmethod
    def _set_paths(cls, local_path: CorePath, create_sub_dirs: bool) -> None:
        cls._CONFIG = local_path / "config"
        cls._DATA = local_path / "data"
        cls._CACHE = local_path / "cache"
        cls._LOGS = local_path / "logs"
        if create_sub_dirs:
            for path in (cls._CONFIG, cls._DATA, cls._CACHE, cls._LOGS):
                path.mkdir(parents=True, exist_ok=True)

    @classmethod
    def _reset(cls) -> None:
        cls._PATH = None
        cls._CONFIG = None
        cls._DATA = None
        cls._CACHE = None
        cls._LOGS = None

    @staticmethod
    def _get_platform() -> str:
        return sys.platform

    @staticmethod
    def _is_platform_valid(platform: str) -> bool:
        return platform in ("win32", "darwin", "linux")
