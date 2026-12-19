import os
from pathlib import Path


class CorePath(Path):
    """Extended Path class with additional path properties."""

    @property
    def is_valid(self) -> bool:
        """Check if the path points to an existing directory."""
        return self.is_dir()

    @property
    def is_empty(self) -> bool:
        """Check if the directory is empty."""
        return self.is_dir() and not any(self.iterdir())

    @property
    def is_readable(self) -> bool:
        """Check if the path is readable."""
        if self.is_dir():
            return os.access(self, os.R_OK | os.X_OK)
        return os.access(self, os.R_OK)

    @property
    def is_writable(self) -> bool:
        """Check if the path is writable."""
        if self.is_dir():
            return os.access(self, os.W_OK | os.X_OK)
        return os.access(self, os.W_OK)
