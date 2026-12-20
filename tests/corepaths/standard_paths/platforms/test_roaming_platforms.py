from pathlib import Path

from pytest import MonkeyPatch

from corepaths.standard_paths.platforms.roaming_platforms import get_windows_roaming


def test_get_windows_roaming(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("APPDATA", str(tmp_path))
    result = get_windows_roaming()
    assert result is not None
    assert result.path == tmp_path
    assert result.config == tmp_path
    assert result.data == tmp_path
    assert result.cache == tmp_path
    assert result.logs == tmp_path


def test_get_windows_roaming_missing_env(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.delenv("APPDATA", raising=False)
    result = get_windows_roaming()
    assert result is None


def test_get_windows_roaming_empty_env(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("APPDATA", "")
    result = get_windows_roaming()
    assert result is None


def test_get_windows_roaming_relative_env(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("APPDATA", "relative/path")
    result = get_windows_roaming()
    assert result is None
