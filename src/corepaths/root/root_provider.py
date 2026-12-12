import sys
from pathlib import Path
from threading import RLock

from corepaths.paths.core_path import CorePath


class RootProvider:
    """Provide the project root directory for different execution modes."""

    _ROOT: CorePath | None = None
    _LOCK = RLock()

    @classmethod
    def initialize(cls, project_path: Path) -> tuple[CorePath | None, Exception | None]:
        """Initialize the project root path.

        Args:
            project_path: Project directory path used in standard Python execution mode.
                          Ignored when running with Nuitka or PyInstaller.

        Returns:
            A tuple containing:
                - CorePath and None if initialization succeeds.
                - None and an exception if initialization fails.
        """
        with cls._LOCK:
            try:
                if cls.is_valid():
                    raise RuntimeError("Root path is initialized.")
                cls._reset()
                if not isinstance(project_path, Path):
                    raise TypeError("Root path must be a Path object.")
                if "__compiled__" in globals():
                    root_path = RootProvider._nuitka_path()
                elif getattr(sys, "frozen", False):
                    root_path = RootProvider._pyinstaller_path()
                else:
                    project_path = project_path.resolve()
                    if not project_path.is_dir():
                        raise ValueError("Root path must be a directory.")
                    root_path = project_path
                if not root_path.is_dir():
                    raise ValueError("Root path must be a directory.")
                cls._ROOT = CorePath(root_path)
                return cls._ROOT, None
            except Exception as e:
                return None, e

    @classmethod
    def is_valid(cls) -> bool:
        """Check if the project root path is valid."""
        with cls._LOCK:
            return cls._ROOT is not None and cls._ROOT.is_dir()

    @classmethod
    def get_path(cls) -> CorePath:
        """Get the project root path.

        Raises:
            RuntimeError: If the project root path is not initialized or is invalid.
        """
        with cls._LOCK:
            root = cls._ROOT
            if root is None or not root.is_dir():
                raise RuntimeError("Root path is not initialized.")
            return root

    @classmethod
    def _reset(cls) -> None:
        with cls._LOCK:
            cls._ROOT = None

    @staticmethod
    def _nuitka_path() -> Path:
        """Get the application directory from Nuitka metadata."""
        return Path(globals()["__compiled__"].containing_dir)

    @staticmethod
    def _pyinstaller_path() -> Path:
        """Get the application directory from the executable path."""
        return Path(sys.executable).resolve().parent
