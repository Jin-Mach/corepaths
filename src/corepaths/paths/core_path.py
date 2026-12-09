import os
from pathlib import Path


class CorePath(Path):
    @property
    def is_valid(self) -> bool:
        return self.is_dir()

    @property
    def is_empty(self) -> bool:
        return self.is_dir() and not any(self.iterdir())

    @property
    def is_readable(self) -> bool:
        return os.access(self, os.R_OK)

    @property
    def is_writable(self) -> bool:
        return os.access(self, os.W_OK)
