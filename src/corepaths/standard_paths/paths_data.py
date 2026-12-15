from dataclasses import dataclass

from corepaths.paths.core_path import CorePath


@dataclass(frozen=True)
class PathsData:
    path: CorePath
    config: CorePath
    data: CorePath
    cache: CorePath
    logs: CorePath
