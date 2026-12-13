# corepaths

Simple cross-platform application path management for Python.

CorePaths is a Python library providing extended path handling and application root directory detection across different execution environments.

## Features

- Extended `pathlib.Path` functionality through `CorePath`.
- Application root directory detection through `RootProvider`.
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
from corepaths.paths.core_path import CorePath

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
from corepaths.root.root_provider import RootProvider

root, error = RootProvider.initialize(Path("/path/to/my_project"))

if error is not None:
    raise error

print(root)
```

In standard Python execution, `project_path` specifies the application root directory. When running with Nuitka or PyInstaller, `project_path` is ignored and the application root directory is determined automatically.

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
|---|---|---|---|
| macOS | Tested | Tested | Tested |
| Windows | Tested | Onefile / One-dir | Onefile / One-dir |

Linux has not been tested.

## License

CorePaths is distributed under the MIT License. See the [LICENSE](LICENSE) file for more information.

## Author

Jindřich Machytka

[GitHub](https://github.com/Jin-Mach)
