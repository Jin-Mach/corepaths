import os
from pathlib import Path

from corepaths.paths.core_path import CorePath
from corepaths.standard_paths.paths_data import PathsData


def get_windows_roaming() -> PathsData | None:
    """Get the standard roaming paths from the Windows roaming app data directory.

    Returns:
        PathsData if APPDATA is an absolute path, or None otherwise.
    """
    app_data = os.environ.get("APPDATA")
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
