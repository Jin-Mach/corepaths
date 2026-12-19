import argparse
import platform
import sys
from importlib.metadata import metadata, version
from pathlib import Path

import corepaths
from corepaths import RootProvider


def main() -> None:
    """Run the command-line interface."""
    parser = argparse.ArgumentParser()
    package_version = version("corepaths")
    parser.add_argument(
        "--version", action="version", version=f"corepaths {package_version}"
    )
    subparser = parser.add_subparsers()
    info_parser = subparser.add_parser("info", help="show package info")
    info_parser.set_defaults(func=info)
    check_parser = subparser.add_parser("check", help="check current path as root path")
    check_parser.set_defaults(func=check)
    args = parser.parse_args()
    if hasattr(args, "func"):
        if args.func == info:
            args.func(package_version)
        else:
            args.func()
    else:
        parser.print_help()


def info(package_version: str) -> None:
    """Display package and environment information.

    Args:
        package_version: Installed package version.
    """
    package_metadata = metadata("corepaths")
    platform_type = sys.platform
    platform_name = "Unknown"
    if platform_type == "win32":
        platform_name = "Windows"
    elif platform_type == "darwin":
        platform_name = "macOS"
    elif platform_type == "linux":
        platform_name = "Linux"
    print("COREPATHS")
    print("-" * len("COREPATHS"))
    print(f"version: {package_version}")
    print("python:", package_metadata["requires-python"])
    print("platform:", platform_name)
    print("architecture:", platform.machine())
    print("location:", Path(corepaths.__file__).parent)


def check() -> None:
    """Check the current working directory as the project root.

    Display root path information, validity, and access permissions.
    """
    try:
        current_path = Path.cwd()
    except OSError as e:
        print("root: not initialized")
        print("error:", str(e))
        sys.exit(1)
    root, error = RootProvider.initialize(current_path)
    if error is not None:
        print("root: not initialized")
        print("error:", str(error))
        sys.exit(1)
    is_valid = root.is_valid
    if not is_valid:
        print("root:", root)
        print("valid:", is_valid)
        sys.exit(1)
    is_readable = root.is_readable
    print("root:", root)
    print("valid:", is_valid)
    if is_readable:
        print("empty:", root.is_empty)
    else:
        print("empty: unable to determine (permission denied)")
    print("readable:", is_readable)
    print("writable:", root.is_writable)
