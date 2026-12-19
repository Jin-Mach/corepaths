import re
from threading import RLock

from corepaths.standard_paths.paths_data import PathsData
from corepaths.standard_paths.providers.local_paths_provider import LocalPathsProvider


class LocalProvider:
    _PATHS: PathsData | None = None
    _LOCK = RLock()

    @classmethod
    def initialize(
        cls, dir_name: str, create_sub_dirs: bool = False
    ) -> tuple[bool, Exception | None]:
        with cls._LOCK:
            try:
                if cls._PATHS is not None and cls.is_valid():
                    return False, RuntimeError("Local paths are already initialized")
                cls._reset()
                if not isinstance(dir_name, str):
                    raise TypeError("dir_name must be a string")
                if re.fullmatch(r"[a-zA-Z0-9_-]+", dir_name) is None:
                    raise ValueError(
                        "dir_name must contain only alphanumeric characters, underscores and hyphens"
                    )
                if not isinstance(create_sub_dirs, bool):
                    raise TypeError("create_sub_dirs must be a bool")
                cls._set_paths(dir_name, create_sub_dirs)
                return True, None
            except Exception as e:
                cls._reset()
                LocalPathsProvider._reset()
                return False, e

    @classmethod
    def is_valid(cls) -> bool:
        with cls._LOCK:
            return cls._PATHS is not None and LocalPathsProvider.is_valid()

    @classmethod
    def get_paths(cls) -> PathsData:
        with cls._LOCK:
            paths = cls._PATHS
            if paths is None:
                raise RuntimeError("Local paths are not initialized.")
            return paths

    @classmethod
    def _set_paths(cls, dir_name: str, create_sub_dirs: bool) -> None:
        state, error = LocalPathsProvider.initialize(dir_name, create_sub_dirs)
        if not state:
            if error is None:
                raise RuntimeError("Paths initialization failed")
            raise error
        cls._PATHS = PathsData(
            path=LocalPathsProvider.get_path(),
            config=LocalPathsProvider.get_config(),
            data=LocalPathsProvider.get_data(),
            cache=LocalPathsProvider.get_cache(),
            logs=LocalPathsProvider.get_logs(),
        )

    @classmethod
    def _reset(cls) -> None:
        cls._PATHS = None
