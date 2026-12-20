import re
from threading import RLock

from corepaths.standard_paths.paths_data import PathsData
from corepaths.standard_paths.providers.roaming_paths_provider import (
    _RoamingPathsProvider,
)


class RoamingProvider:
    """Provide Windows-specific roaming application paths."""

    _PATHS: PathsData | None = None
    _LOCK = RLock()

    @classmethod
    def initialize(
        cls, dir_name: str, create_sub_dirs: bool = False
    ) -> tuple[bool, Exception | None]:
        """Initialize the roaming application paths.

        Args:
            dir_name: Application directory name used under the platform paths.
            create_sub_dirs: Whether to create the additional path directories.

        Returns:
            A tuple containing:
                - True and None if initialization succeeds.
                - False and an exception if initialization fails.
        """
        with cls._LOCK:
            try:
                if cls._PATHS is not None and cls.is_valid():
                    return False, RuntimeError("Roaming paths are already initialized")
                cls._reset()
                if not isinstance(dir_name, str):
                    raise TypeError("dir_name must be a string")
                dir_name = dir_name.strip()
                if re.fullmatch(r"[a-zA-Z0-9 _-]+", dir_name) is None:
                    raise ValueError(
                        "dir_name must contain only alphanumeric characters, spaces, underscores and hyphens"
                    )
                RoamingProvider._check_reserved(dir_name)
                if not isinstance(create_sub_dirs, bool):
                    raise TypeError("create_sub_dirs must be a bool")
                cls._set_paths(dir_name, create_sub_dirs)
                return True, None
            except Exception as e:
                cls._reset()
                _RoamingPathsProvider._reset()
                return False, e

    @classmethod
    def is_valid(cls) -> bool:
        """Check if the roaming application paths are initialized and valid."""
        with cls._LOCK:
            return cls._PATHS is not None and _RoamingPathsProvider.is_valid()

    @classmethod
    def get_paths(cls) -> PathsData:
        """Get the initialized roaming application paths.

        Raises:
            RuntimeError: If the roaming application paths are not initialized or valid.
        """
        with cls._LOCK:
            paths = cls._PATHS
            if paths is None or not cls.is_valid():
                raise RuntimeError("Roaming paths are not initialized or valid.")
            return paths

    @classmethod
    def _set_paths(cls, dir_name: str, create_sub_dirs: bool) -> None:
        state, error = _RoamingPathsProvider.initialize(dir_name, create_sub_dirs)
        if not state:
            if error is None:
                raise RuntimeError("Paths initialization failed")
            raise error
        cls._PATHS = PathsData(
            path=_RoamingPathsProvider.get_path(),
            config=_RoamingPathsProvider.get_config(),
            data=_RoamingPathsProvider.get_data(),
            cache=_RoamingPathsProvider.get_cache(),
            logs=_RoamingPathsProvider.get_logs(),
        )

    @classmethod
    def _reset(cls) -> None:
        cls._PATHS = None

    @staticmethod
    def _check_reserved(dir_name: str) -> None:
        reserved_names = {
            "CON",
            "PRN",
            "AUX",
            "NUL",
        }
        for number in range(1, 10):
            reserved_names.add(f"COM{number}")
            reserved_names.add(f"LPT{number}")
        name = dir_name.split(".")[0].upper()
        if name in reserved_names:
            raise ValueError("dir_name cannot be a reserved Windows name")
