# corepaths

Simple cross-platform application path management for Python.

CorePaths is a Python library for extended path handling, application root detection, and platform-specific application paths.

## Features

- Extended `pathlib.Path` functionality through `CorePath`.
- Application root directory detection through `RootProvider`.
- Standard local application paths through `LocalProvider`.
- Standard roaming application paths through `RoamingProvider` (Windows only).
- Support for standard Python execution.
- Support for applications bundled with Nuitka.
- Support for applications bundled with PyInstaller.

## Requirements

- Python 3.14 or newer.

## Installation

Install CorePaths using pip:

```bash
pip install corepaths
```

Or using uv:

```bash
uv add corepaths
```

## Usage

### CorePath

`CorePath` extends `pathlib.Path` with additional properties for checking directory status and access permissions.

```python
from corepaths import CorePath

path = CorePath("/path/to/directory")

print(path.is_valid)
print(path.is_empty)
print(path.is_readable)
print(path.is_writable)
```

### RootProvider

`RootProvider` provides the application root directory for different execution modes.

```python
from pathlib import Path
from corepaths import RootProvider

root, error = RootProvider.initialize(Path("/path/to/my_project"))

if error is not None:
    raise error

print(root)
```

In standard Python execution, `project_path` specifies the application root directory. When running with Nuitka or PyInstaller, `project_path` is ignored and the application root directory is determined automatically.

### LocalProvider

`LocalProvider` provides standard local paths for an application. Initialize it with an application directory name:

```python
from corepaths import LocalProvider

initialized, error = LocalProvider.initialize("my_app", create_sub_dirs=True)

if error is not None:
    raise error

paths = LocalProvider.get_paths()
print(paths.path)
```

The provider selects platform-specific base paths and adds `dir_name` to each path. The `path` directory is always created during initialization. By default, `create_sub_dirs` is `False`. When set to `True`, an additional subdirectory is created inside each path: `config`, `data`, `cache`, and `logs`, respectively.

| Path | Description |
|---|---|
| `path` | Application directory. |
| `config` | Application configuration directory. |
| `data` | Application data directory. |
| `cache` | Application cache directory. |
| `logs` | Application log directory. |

### RoamingProvider

`RoamingProvider` provides Windows roaming application paths using the `%APPDATA%` base path. Initialize it with an application directory name:

```python
from corepaths import RoamingProvider

initialized, error = RoamingProvider.initialize("my_app", create_sub_dirs=True)

if error is not None:
    raise error

paths = RoamingProvider.get_paths()
print(paths.path)
```

The provider is supported only on Windows. It adds `dir_name` to the roaming base path and returns the same path structure as `LocalProvider`: `path`, `config`, `data`, `cache`, and `logs`. The `path` directory is always created during initialization. By default, `create_sub_dirs` is `False`; when set to `True`, an additional subdirectory is created inside each of the `config`, `data`, `cache`, and `logs` paths.

| Path | Description |
|---|---|
| `path` | Application directory. |
| `config` | Application configuration directory. |
| `data` | Application data directory. |
| `cache` | Application cache directory. |
| `logs` | Application log directory. |

## API Reference

### CorePath

| Property | Description |
|---|---|
| `is_valid` | Checks whether the path points to an existing directory. |
| `is_empty` | Checks whether the directory is empty. |
| `is_readable` | Checks whether the path is readable. |
| `is_writable` | Checks whether the path is writable. |

### RootProvider

| Method | Description |
|---|---|
| `initialize(project_path)` | Initializes the application root directory. Returns `(CorePath, None)` on success or `(None, Exception)` on failure. |
| `is_valid()` | Checks whether the application root directory is initialized and valid. |
| `get_path()` | Returns the initialized application root directory. Raises `RuntimeError` if it is not initialized or is invalid. |

The `project_path` argument must be a `pathlib.Path` object. In standard Python execution, it must point to an existing directory. The argument is required in all execution modes, even though its value is ignored when running with Nuitka or PyInstaller.

### LocalProvider

| Method | Description |
|---|---|
| `initialize(dir_name, create_sub_dirs=False)` | Initializes the local application paths. Returns `(True, None)` on success or `(False, Exception)` on failure. |
| `is_valid()` | Checks whether the local application paths are initialized and valid. |
| `get_paths()` | Returns the initialized paths as a `PathsData` object. Raises `RuntimeError` if they are not initialized. |

`dir_name` must contain only letters, numbers, spaces, underscores, and hyphens. Initialization always creates the `path` directory. When `create_sub_dirs` is `True`, the provider also creates a dedicated subdirectory inside each of the `config`, `data`, `cache`, and `logs` paths.

### RoamingProvider

| Method | Description |
|---|---|
| `initialize(dir_name, create_sub_dirs=False)` | Initializes the Windows roaming application paths. Returns `(True, None)` on success or `(False, Exception)` on failure. |
| `is_valid()` | Checks whether the roaming application paths are initialized and valid. |
| `get_paths()` | Returns the initialized roaming paths as a `PathsData` object. Raises `RuntimeError` if they are not initialized. |

`dir_name` must contain only letters, numbers, spaces, underscores, and hyphens. Initialization uses `%APPDATA%` as the base path and always creates the `path` directory. When `create_sub_dirs` is `True`, the provider also creates a dedicated subdirectory inside each of the `config`, `data`, `cache`, and `logs` paths. `RoamingProvider` is available only on Windows.


## Command-line interface (CLI)

CorePaths provides a command-line interface for inspecting the package and checking the current working directory.

### Available commands

The CLI commands are available after installing CorePaths.

Show package information:

```bash
corepaths info
```

Check the current working directory as the project root:

```bash
corepaths check
```

Display the installed package version:

```bash
corepaths --version
```

Display available commands and options:

```bash
corepaths --help
```

## Tested Environments

The library has been tested on:

| Platform | Standard Python | PyInstaller | Nuitka |
|----------|-----------------|----------------------------|----------------------------|
| macOS | Passed| Passed (one-file, one-dir) | Passed (one-file, one-dir) |
| Windows | Passed| Passed (one-file, one-dir) | Passed (one-file, one-dir) |

Linux has not been tested.

## License

CorePaths is distributed under the MIT License. See the [LICENSE](LICENSE) file for more information.

## Author

Jindřich Machytka

[GitHub](https://github.com/Jin-Mach)
