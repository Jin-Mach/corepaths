from dataclasses import dataclass

from corepaths.paths.core_path import CorePath


@dataclass(frozen=True)
class PathsData:
    """Store the standard paths for an application.

    Attributes:
        path: Application directory path.
        config: Application configuration directory path.
        data: Application data directory path.
        cache: Application cache directory path.
        logs: Application log directory path.
    """

    path: CorePath
    config: CorePath
    data: CorePath
    cache: CorePath
    logs: CorePath
